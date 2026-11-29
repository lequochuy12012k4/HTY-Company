from django.contrib import admin
from apps.documents.models import Author, Document, Favorite

admin.site.register(Author)
admin.site.register(Document)
admin.site.register(Favorite)