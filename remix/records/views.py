from django.shortcuts import get_object_or_404, redirect
from fbv.decorators import render_html, render_json

from .emails import send_review_email
from .forms import ReviewForm
from .models import Record


@render_html("records/record_list.html")
def record_list(request):
    return {"records": Record.objects.select_related("artist")}


@render_json
def record_json(request):
    return Record.objects.values("id", "title", "year", "format")


@render_html("records/record_detail.html")
def record_detail(request, pk):
    record = get_object_or_404(Record.objects.select_related("artist"), pk=pk)
    form = ReviewForm(request.POST or None)

    if request.is_post and form.is_valid():
        form.instance.record = record
        review = form.save()
        # Sent after the response
        send_review_email.schedule(record.title, review.name)
        if not request.is_ajax:
            return redirect("record_detail", pk=pk)
        form = ReviewForm()

    context = {"record": record, "form": form}
    if request.is_ajax:
        context["TEMPLATE"] = "records/_reviews.html"
    return context
