import datetime

from dj_typed_models import Char, DateTime, ForeignKey, Text, TypedModel
from django.db import models


class Format(models.TextChoices):
    VINYL = "vinyl"
    CD = "cd"
    TAPE = "tape"


class Artist(TypedModel, ordering=["name"]):
    name: str = Char(max_length=100, unique=True)

    def __str__(self) -> str:
        return self.name


class Record(TypedModel, ordering=["title"]):
    title: str
    artist: Artist = ForeignKey(related_name="records")
    year: int | None = None
    format: Format = Format.VINYL

    def __str__(self) -> str:
        return self.title

    def more_by_artist(self, limit: int) -> models.QuerySet:
        return self.artist.records.exclude(pk=self.pk)[:limit]


class Review(TypedModel, ordering=["-created"]):
    record: Record = ForeignKey(related_name="reviews")
    name: str
    rating: int = 5
    body: str = Text()
    created: datetime.datetime = DateTime(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.name}: {self.rating}"
