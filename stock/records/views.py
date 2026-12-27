from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .emails import send_review_email
from .forms import ReviewForm
from .models import Record


def record_list(request):
    records = Record.objects.select_related("artist")

    return render(request, "records/record_list.html", {"records": records})


def record_json(request):
    records = Record.objects.values("id", "title", "year", "format")

    return JsonResponse(list(records), safe=False)


def record_detail(request, pk):
    record = get_object_or_404(Record.objects.select_related("artist"), pk=pk)
    form = ReviewForm(request.POST or None)
    is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if request.method == "POST" and form.is_valid():
        form.instance.record = record
        review = form.save()
        # The visitor waits for this
        send_review_email(record.title, review.name)
        if not is_ajax:
            return redirect("record_detail", pk=pk)
        form = ReviewForm()

    template = "records/_reviews.html" if is_ajax else "records/record_detail.html"
    return render(
        request,
        template,
        {"record": record, "form": form, "more": record.more_by_artist(limit=3)},
    )
