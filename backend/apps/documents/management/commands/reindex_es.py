from django.core.management.base import BaseCommand
from apps.documents.models import Author, Document
from apps.documents.services.es_service import ensure_indexes, index_author, index_document


class Command(BaseCommand):
    help = "Đồng bộ toàn bộ Authors và Documents hiện có từ PostgreSQL lên Elasticsearch"

    def add_arguments(self, parser):
        parser.add_argument(
            "--recreate",
            action="store_true",
            help="Xóa index Elasticsearch cũ và tạo lại mapping mới trước khi đồng bộ",
        )

    def handle(self, *args, **options):
        recreate = options["recreate"]
        ensure_indexes(recreate=recreate)

        if recreate:
            self.stdout.write(self.style.WARNING("Recreated Elasticsearch indexes with latest mappings."))

        authors = Author.objects.all()
        author_count = 0
        for author in authors:
            index_author(author)
            author_count += 1
        self.stdout.write(self.style.SUCCESS(f"Indexed {author_count} authors -> ES."))

        docs = (
            Document.objects.select_related("author", "uploaded_by", "category")
            .prefetch_related("tags", "shares")
            .all()
        )
        doc_count = 0
        for doc in docs:
            index_document(doc)
            doc_count += 1
        self.stdout.write(self.style.SUCCESS(f"Indexed {doc_count} documents -> ES."))