from django.contrib import admin

from .models import Artist, Record, Review

admin.site.register([Artist, Record, Review])
