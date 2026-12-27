from django.db import models


class Format(models.TextChoices):
    VINYL = "vinyl"
    CD = "cd"
    TAPE = "tape"


class Artist(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Record(models.Model):
    title = models.CharField(max_length=255)
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name="records")
    year = models.IntegerField(null=True, blank=True)
    format = models.CharField(max_length=5, choices=Format.choices, default=Format.VINYL)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    def more_by_artist(self, limit):
        return self.artist.records.exclude(pk=self.pk)[:limit]


class Review(models.Model):
    record = models.ForeignKey(Record, on_delete=models.CASCADE, related_name="reviews")
    name = models.CharField(max_length=255)
    rating = models.IntegerField(default=5)
    body = models.TextField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name}: {self.rating}"
