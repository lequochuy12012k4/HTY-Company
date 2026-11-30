from django.contrib import admin
from apps.documents.models import Author, Document, Favorite, Category, Tag, SavedSearch, DocumentShare, DocumentComment, PublicShareLink

admin.site.register(Author)
admin.site.register(Document)
admin.site.register(Favorite)
admin.site.register(Category)
admin.site.register(Tag)
admin.site.register(SavedSearch)
admin.site.register(DocumentComment)
admin.site.register(DocumentShare)
admin.site.register(PublicShareLink)