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


def ensure_indexes(recreate: bool = False):
    es = get_es_client()

    if recreate:
        if es.indices.exists(index=DOCUMENT_INDEX):
            es.indices.delete(index=DOCUMENT_INDEX)
        if es.indices.exists(index=AUTHOR_INDEX):
            es.indices.delete(index=AUTHOR_INDEX)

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
                    "file_size": {"type": "long"},
                    "author_id": {"type": "keyword"},
                    "author_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "category_id": {"type": "keyword"},
                    "category_name": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "tag_ids": {"type": "keyword"},
                    "tags": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "department": {"type": "keyword"},
                    "uploaded_by": {"type": "keyword"},
                    "created_at": {"type": "date"},
                    "updated_at": {"type": "date"},
                    "visibility": {"type": "keyword"},
                    "uploaded_by_id": {"type": "keyword"},
                    "shared_user_ids": {"type": "keyword"},
                    "shared_departments": {"type": "keyword"}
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
            chunks, total_len = [], 0
            for page in reader.pages[:max_pdf_pages]:
                text = page.extract_text() or ""
                chunks.append(text)
                total_len += len(text)
                if total_len >= max_chars:
                    break
            return "\n".join(chunks)[:max_chars]
        elif file_type == "docx":
            doc = docx.Document(file_path)
            chunks, total_len = [], 0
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
    tags_qs = list(doc.tags.all())
    shares_qs = list(doc.shares.all())
    body = {
        "id": str(doc.id),
        "title": doc.title,
        "description": doc.description,
        "content": content,
        "file_type": doc.file_type,
        "file_size": doc.file_size,
        "author_id": str(doc.author.id) if doc.author else None,
        "author_name": doc.author.name if doc.author else "",
        "category_id": str(doc.category.id) if doc.category else None,
        "category_name": doc.category.name if doc.category else "",
        "tag_ids": [str(t.id) for t in tags_qs],
        "tags": [t.name for t in tags_qs],
        "department": doc.uploaded_by.department or "",
        "uploaded_by": doc.uploaded_by.username,
        "created_at": doc.created_at.isoformat(),
        "updated_at": doc.updated_at.isoformat(),
        "visibility": doc.visibility,
        "uploaded_by_id": str(doc.uploaded_by_id),
        "shared_user_ids": [str(s.shared_with_user_id) for s in shares_qs if s.shared_with_user_id],
        "shared_departments": [s.shared_with_department for s in shares_qs if s.shared_with_department],
    }
    es.index(index=DOCUMENT_INDEX, id=str(doc.id), document=body)


def delete_document_from_es(doc_id: str):
    es = get_es_client()
    if es.indices.exists(index=DOCUMENT_INDEX):
        try:
            es.delete(index=DOCUMENT_INDEX, id=str(doc_id))
        except NotFoundError:
            pass


def _normalize_date_bound(value: str, is_end: bool = False) -> str:
    if len(value) == 10:  # YYYY-MM-DD
        return f"{value}T23:59:59.999999+07:00" if is_end else f"{value}T00:00:00+07:00"
    return value


def search_documents_es(
    query: str = "",
    search_mode: str = "smart",
    file_types: list = None,
    author_id: str = None,
    department: str = None,
    category_ids: list = None,
    tag_ids: list = None,
    created_from: str = None,
    created_to: str = None,
    updated_from: str = None,
    updated_to: str = None,
    min_size: int = None,
    max_size: int = None,
    sort_by: str = "relevance",
    page: int = 1,
    page_size: int = 10,
    current_user=None
):
    ensure_indexes()
    es = get_es_client()

    # 1. Chế độ tìm kiếm toàn văn
    if query:
        # Tự động dùng phrase nếu user bọc từ khóa trong ngoặc kép "..."
        if query.startswith('"') and query.endswith('"') and len(query) > 2:
            search_mode = "phrase"
            query = query[1:-1].strip()

        if search_mode == "phrase":
            must_clause = {
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "author_name^2", "category_name^2", "tags^2", "description^1.5", "content"],
                    "type": "phrase",
                }
            }
        elif search_mode == "wildcard":
            pattern = query.lower() if ("*" in query or "?" in query) else f"*{query.lower()}*"
            must_clause = {
                "bool": {
                    "should": [
                        {"wildcard": {"title": {"value": pattern, "case_insensitive": True, "boost": 3}}},
                        {"wildcard": {"author_name": {"value": pattern, "case_insensitive": True, "boost": 2}}},
                        {"wildcard": {"tags": {"value": pattern, "case_insensitive": True, "boost": 2}}},
                        {"wildcard": {"description": {"value": pattern, "case_insensitive": True}}},
                    ],
                    "minimum_should_match": 1,
                }
            }
        else:  # smart: kết hợp fuzzy + prefix
            must_clause = {
                "bool": {
                    "should": [
                        {
                            "multi_match": {
                                "query": query,
                                "fields": ["title^3", "author_name^2", "category_name^2", "tags^2", "description^1.5", "content"],
                                "fuzziness": "AUTO",
                            }
                        },
                        {
                            "multi_match": {
                                "query": query,
                                "fields": ["title^3", "author_name^2", "category_name^2", "tags^2", "description"],
                                "type": "phrase_prefix",
                            }
                        },
                    ],
                    "minimum_should_match": 1,
                }
            }
    else:
        must_clause = {"match_all": {}}
    if current_user and current_user.role != "ADMIN":
        vis_should = [
            {"term": {"visibility": "PUBLIC"}},
            {"term": {"uploaded_by_id": str(current_user.id)}},
            {"term": {"shared_user_ids": str(current_user.id)}},
        ]
        if current_user.department:
            vis_should.append({"term": {"shared_departments": current_user.department}})
            vis_should.append({
                "bool": {
                    "must": [
                        {"term": {"visibility": "DEPARTMENT"}},
                        {"term": {"department": current_user.department}},
                    ]
                }
            })
        filter_clauses.append({"bool": {"should": vis_should, "minimum_should_match": 1}})
    # 2. Bộ lọc nâng cao
    filter_clauses = []
    if file_types:
        filter_clauses.append({"terms": {"file_type": [ft.lower() for ft in file_types]}})
    if author_id:
        filter_clauses.append({"term": {"author_id": str(author_id)}})
    if department:
        filter_clauses.append({"term": {"department": department}})
    if category_ids:
        filter_clauses.append({"terms": {"category_id": [str(cid) for cid in category_ids]}})
    if tag_ids:
        filter_clauses.append({"terms": {"tag_ids": [str(tid) for tid in tag_ids]}})

    if created_from or created_to:
        date_range = {}
        if created_from:
            date_range["gte"] = _normalize_date_bound(created_from, is_end=False)
        if created_to:
            date_range["lte"] = _normalize_date_bound(created_to, is_end=True)
        filter_clauses.append({"range": {"created_at": date_range}})

    if updated_from or updated_to:
        upd_range = {}
        if updated_from:
            upd_range["gte"] = _normalize_date_bound(updated_from, is_end=False)
        if updated_to:
            upd_range["lte"] = _normalize_date_bound(updated_to, is_end=True)
        filter_clauses.append({"range": {"updated_at": upd_range}})

    if min_size is not None or max_size is not None:
        size_range = {}
        if min_size is not None:
            size_range["gte"] = min_size
        if max_size is not None:
            size_range["lte"] = max_size
        filter_clauses.append({"range": {"file_size": size_range}})

    # 3. Sắp xếp
    sort_map = {
        "newest": [{"created_at": "desc"}],
        "oldest": [{"created_at": "asc"}],
        "largest": [{"file_size": "desc"}],
        "smallest": [{"file_size": "asc"}],
        "relevance": ["_score", {"created_at": "desc"}],
    }
    sort_clause = sort_map.get(sort_by, sort_map["relevance"])

    from_offset = (page - 1) * page_size
    resp = es.search(
        index=DOCUMENT_INDEX,
        query={"bool": {"must": [must_clause], "filter": filter_clauses}},
        highlight={
            "fields": {
                "title": {},
                "author_name": {},
                "category_name": {},
                "tags": {},
                "description": {},
                "content": {"fragment_size": 150, "number_of_fragments": 2},
            }
        },
        sort=sort_clause,
        from_=from_offset,
        size=page_size,
    )

    total = resp["hits"]["total"]["value"]
    hits = [
        {"id": str(hit["_source"]["id"]), "score": hit["_score"], "highlight": hit.get("highlight", {})}
        for hit in resp["hits"]["hits"]
    ]
    return hits, total


# ==================== AUTHOR INDEXING & SEARCH ====================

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
        {"id": str(hit["_source"]["id"]), "score": hit["_score"], "highlight": hit.get("highlight", {})}
        for hit in resp["hits"]["hits"]
    ]
    return hits, total