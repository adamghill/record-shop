from dj_raincheck import raincheck
from django.core.mail import send_mail


@raincheck
def send_review_email(title, name):
    send_mail(f"New review of {title}", f"From {name}", None, ["shop@example.com"])
