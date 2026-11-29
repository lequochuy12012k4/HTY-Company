import os
import logging
from elasticsearch import Elasticsearch, NotFoundError
from django.conf import settings
from pypdf import PdfReader
import docx

logger = logging.getLogger(__name__)
DOCUMENT_INDEX = "hty_documents"
AUTHOR_INDEX = "hty_authors"


def get_es_client() -> Elasticsearch:
    return Elasticsearch(settings.ELASTICSEARCH_URL)


def ensure_indexes():
    es = get_es_client()

    if not es.indices.exists(index=DOCUMENT_INDEX):
        es.indices.create(
            index=DOCUMENT_INDEX,
            mappings={
                "properties": {
                    "id": {"type": "keyword"},
                    "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "description": {"type": "text"},
                    "content": {"type": "text"},
                    "file_type": {"type": "keyword"},
                    "author_id": {"type": "keyword"},
                    "author_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "uploaded_by": {"type": "keyword"},
                    "created_at": {"type": "date"},
                }
            },
        )

    if not es.indices.exists(index=AUTHOR_INDEX):
        es.indices.create(
            index=AUTHOR_INDEX,
            mappings={
                "properties": {
                    "id": {"type": "keyword"},
                    "name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "email": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "department": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "bio": {"type": "text"},
                    "created_at": {"type": "date"},
                }
            },
        )

def extract_text_from_file(file_path: str, file_type: str) -> str:
    if not file_path or not os.path.exists(file_path):
        return ""
    max_chars = 50000
    max_pdf_pages = 50
    try:
        if file_type == "pdf":
            reader = PdfReader(file_path)
            chunks = []
            total_len = 0
            for page in reader.pages[:max_pdf_pages]:
                text = page.extract_text() or ""
                chunks.append(text)
                total_len += len(text)
                if total_len >= max_chars:
                    break
            return "\n".join(chunks)[:max_chars]

        elif file_type == "docx":
            doc = docx.Document(file_path)
            chunks = []
            total_len = 0
            for p in doc.paragraphs:
                chunks.append(p.text)
                total_len += len(p.text)
                if total_len >= max_chars:
                    break
            return "\n".join(chunks)[:max_chars]

        elif file_type in ("txt", "md", "csv"):
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read(max_chars)
    except Exception as e:
        logger.warning(f"Could not extract text from {file_path}: {e}")
    return ""

def index_document(doc):
    ensure_indexes()
    es = get_es_client()
    file_path = doc.file.path if doc.file else ""
    content = extract_text_from_file(file_path, doc.file_type)

    body = {
        "id": str(doc.id),
        "title": doc.title,
        "description": doc.description,
        "content": content,
        "file_type": doc.file_type,
        "author_id": str(doc.author.id) if doc.author else None,
        "author_name": doc.author.name if doc.author else "",
        "uploaded_by": doc.uploaded_by.username,
        "created_at": doc.created_at.isoformat(),
    }
    es.index(index=DOCUMENT_INDEX, id=str(doc.id), document=body)

def delete_document_from_es(doc_id: str):
    es = get_es_client()
    if es.indices.exists(index=DOCUMENT_INDEX):
        try:
            es.delete(index=DOCUMENT_INDEX, id=str(doc_id))
        except NotFoundError:
            pass

def search_documents_es(
    query: str,
    file_type: str = None,
    author_id: str = None,
    page: int = 1,
    page_size: int = 10,
):
    ensure_indexes()
    es = get_es_client()

    if query:
        must_clause = {
            "bool": {
                "should": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["title^3", "author_name^2", "description^1.5", "content"],
                            "fuzziness": "AUTO",
                        }
                    },
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["title^3", "author_name^2", "description"],
                            "type": "phrase_prefix",
                        }
                    },
                ],
                "minimum_should_match": 1,
            }
        }
    else:
        must_clause = {"match_all": {}}

    filter_clauses = []
    if file_type:
        filter_clauses.append({"term": {"file_type": file_type.lower()}})
    if author_id:
        filter_clauses.append({"term": {"author_id": str(author_id)}})

    from_offset = (page - 1) * page_size
    resp = es.search(
        index=DOCUMENT_INDEX,
        query={"bool": {"must": [must_clause], "filter": filter_clauses}},
        highlight={
            "fields": {
                "title": {},
                "author_name": {},
                "description": {},
                "content": {"fragment_size": 150, "number_of_fragments": 2},
            }
        },
        from_=from_offset,
        size=page_size,
    )

    total = resp["hits"]["total"]["value"]
    hits = [
        {
            "id": str(hit["_source"]["id"]),
            "score": hit["_score"],
            "highlight": hit.get("highlight", {}),
        }
        for hit in resp["hits"]["hits"]
    ]
    return hits, total

def index_author(author):
    ensure_indexes()
    es = get_es_client()
    body = {
        "id": str(author.id),
        "name": author.name,
        "email": author.email or "",
        "department": author.department,
        "bio": author.bio,
        "created_at": author.created_at.isoformat(),
    }
    es.index(index=AUTHOR_INDEX, id=str(author.id), document=body)


def delete_author_from_es(author_id: str):
    es = get_es_client()
    if es.indices.exists(index=AUTHOR_INDEX):
        try:
            es.delete(index=AUTHOR_INDEX, id=str(author_id))
        except NotFoundError:
            pass

def search_authors_es(query: str, department: str = None, page: int = 1, page_size: int = 10):
    ensure_indexes()
    es = get_es_client()

    if query:
        must_clause = {
            "bool": {
                "should": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["name^3", "email^2", "department^1.5", "bio"],
                            "fuzziness": "AUTO",
                        }
                    },
                    {
                        "multi_match": {
                            "query": query,
                            "fields": ["name^3", "email^2", "department"],
                            "type": "phrase_prefix",
                        }
                    },
                ],
                "minimum_should_match": 1,
            }
        }
    else:
        must_clause = {"match_all": {}}

    filter_clauses = []
    if department:
        filter_clauses.append({"term": {"department.keyword": department}})

    from_offset = (page - 1) * page_size
    resp = es.search(
        index=AUTHOR_INDEX,
        query={"bool": {"must": [must_clause], "filter": filter_clauses}},
        highlight={
            "fields": {
                "name": {},
                "email": {},
                "department": {},
                "bio": {"fragment_size": 150, "number_of_fragments": 1},
            }
        },
        from_=from_offset,
        size=page_size,
    )

    total = resp["hits"]["total"]["value"]
    hits = [
        {
            "id": str(hit["_source"]["id"]),
            "score": hit["_score"],
            "highlight": hit.get("highlight", {}),
        }
        for hit in resp["hits"]["hits"]
    ]
    return hits, total