from django.core.management.base import BaseCommand
from apps.documents.models import Author, Document
from apps.documents.services.es_service import ensure_indexes, index_author, index_document


class Command(BaseCommand):
    help = "Đồng bộ toàn bộ Authors và Documents hiện có từ PostgreSQL lên Elasticsearch"

    def handle(self, *args, **options):
        ensure_indexes()

        authors = Author.objects.all()
        for author in authors:
            index_author(author)
        self.stdout.write(self.style.SUCCESS(f"Indexed {authors.count()} authors."))

        docs = Document.objects.select_related("author", "uploaded_by").all()
        for doc in docs:
            index_document(doc)
        self.stdout.write(self.style.SUCCESS(f"Indexed {docs.count()} documents."))