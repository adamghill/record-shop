"""The same tests run against stock/ and remix/ (see the justfile)."""

import pytest
from django.core import mail
from django.core.management import call_command
from django.db import connection
from django.urls import reverse

from records.models import Artist, Record, Review

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def _run_in_this_thread(settings):
    # dj-raincheck's threads would get their own in-memory database. Stock ignores this.
    settings.RAINCHECK_RUN_ASYNC = False


@pytest.fixture
def record():
    artist = Artist.objects.create(name="Dizzy Gillespie")
    return Record.objects.create(title="Groovin' High", artist=artist, year=1955)


def test_models_match_the_shared_migration():
    call_command("makemigrations", check=True, dry_run=True)


def test_sqlite_is_tuned():
    with connection.cursor() as cursor:
        assert cursor.execute("PRAGMA synchronous").fetchone() == (1,)
        assert cursor.execute("PRAGMA cache_size").fetchone() == (2000,)


def test_empty_list(client):
    assert "The crates are empty." in client.get("/").text


def test_list(client, record):
    Record.objects.create(title="Untitled", artist=record.artist, format="cd")
    html = client.get("/").text

    assert "Groovin&#x27; High</a> by Dizzy Gillespie" in html
    assert html.count('class="year"') == 1
    assert "(1955)" in html
    assert "Vinyl" in html
    assert "Cd" in html
    assert "The crates are empty." not in html
    assert "<dj-" not in html
    assert "dj-for" not in html


def test_json(client, record):
    assert client.get("/records.json").json() == [
        {"id": record.pk, "title": "Groovin' High", "year": 1955, "format": "vinyl"}
    ]


def test_detail(client, record):
    html = client.get(reverse("record_detail", args=[record.pk])).text

    assert "<title>Groovin&#x27; High</title>" in html
    assert "Dizzy Gillespie, 1955" in html
    assert "No reviews yet." in html
    assert "csrfmiddlewaretoken" in html


def test_detail_without_a_year(client, record):
    Record.objects.update(year=None)

    assert "Dizzy Gillespie, year unknown" in client.get(f"/records/{record.pk}/").text


def test_more_by_this_artist(client, record):
    url = f"/records/{record.pk}/"
    assert "Nothing else in the crates." in client.get(url).text

    other = Record.objects.create(title="Bootleg", artist=record.artist)
    Record.objects.create(title="Zodiac Suite", artist=Artist.objects.create(name="Mary"))
    html = client.get(url).text

    assert f'<a href="/records/{other.pk}/">Bootleg</a>' in html
    assert f'<a href="{url}">' not in html
    assert "Zodiac Suite" not in html
    assert "Nothing else in the crates." not in html

    # Only the first three, by title
    for title in ("Afro", "Anthropology", "Zebra"):
        Record.objects.create(title=title, artist=record.artist)
    html = client.get(url).text
    assert html.count('<li><a href="/records/') == 3
    assert "Bootleg" in html
    assert "Zebra" not in html


def test_missing_record(client):
    assert client.get("/records/1/").status_code == 404


def test_add_review(client, record):
    url = reverse("record_detail", args=[record.pk])
    response = client.post(url, {"name": "Ada", "rating": 4, "body": "Swings <hard>."})

    assert response.status_code == 302
    assert response.url == url
    assert [m.subject for m in mail.outbox] == ["New review of Groovin' High"]

    html = client.get(url).text
    assert "Ada: 4/5" in html
    assert "Swings &lt;hard&gt;." in html
    assert "No reviews yet." not in html


def test_invalid_review(client, record):
    response = client.post(f"/records/{record.pk}/", {"name": "Ada", "rating": 4})

    assert response.status_code == 200
    assert "This field is required." in response.text
    assert not Review.objects.exists()
    assert mail.outbox == []


def test_add_review_with_ajax(client, record):
    url = reverse("record_detail", args=[record.pk])
    data = {"name": "Ada", "rating": 4, "body": "Swings."}
    response = client.post(url, data, headers={"X-Requested-With": "XMLHttpRequest"})

    # Only the reviews and an empty form come back
    assert response.status_code == 200
    assert "Ada: 4/5" in response.text
    assert "No reviews yet." not in response.text
    assert 'value="Ada"' not in response.text
    assert "csrfmiddlewaretoken" in response.text
    assert "<html" not in response.text
    assert "<h1" not in response.text
    assert Review.objects.count() == 1
    assert len(mail.outbox) == 1


def test_invalid_review_with_ajax(client, record):
    response = client.post(
        f"/records/{record.pk}/",
        {"name": "Ada", "rating": 4},
        headers={"X-Requested-With": "XMLHttpRequest"},
    )

    assert response.status_code == 200
    assert "This field is required." in response.text
    assert 'value="Ada"' in response.text
    assert "<html" not in response.text
    assert not Review.objects.exists()


def test_admin(admin_client, record):
    assert "Groovin&#x27; High" in admin_client.get("/admin/records/record/").text
    change = admin_client.get(f"/admin/records/record/{record.pk}/change/")
    assert '<option value="vinyl" selected>Vinyl</option>' in change.text


def test_css(client, settings, tmp_path):
    settings.STATIC_ROOT = tmp_path
    assert 'rel="stylesheet"' in client.get("/").text
