import logging
import os
import docx
from django.conf import settings
from elasticsearch import Elasticsearch, NotFoundError as ESNotFoundError
from opensearchpy import OpenSearch, NotFoundError as OSNotFoundError
from pypdf import PdfReader

logger = logging.getLogger(__name__)
DOCUMENT_INDEX = "hty_documents"
AUTHOR_INDEX = "hty_authors"
USE_OPENSEARCH = os.getenv("SEARCH_BACKEND", "elasticsearch").lower() == "opensearch"


def get_search_client():
    if USE_OPENSEARCH:
        return OpenSearch(
            settings.ELASTICSEARCH_URL,
            use_ssl=settings.ELASTICSEARCH_URL.startswith("https"),
            verify_certs=True,
        )
    return Elasticsearch(settings.ELASTICSEARCH_URL)


def _create_index(client, index_name: str, mappings: dict):
    if USE_OPENSEARCH:
        client.indices.create(index=index_name, body={"mappings": mappings})
    else:
        client.indices.create(index=index_name, mappings=mappings)


def _index_doc(client, index_name: str, doc_id: str, body: dict):
    if USE_OPENSEARCH:
        client.index(index=index_name, id=doc_id, body=body)
    else:
        client.index(index=index_name, id=doc_id, document=body)


def _delete_doc(client, index_name: str, doc_id: str):
    if not client.indices.exists(index=index_name):
        return
    try:
        client.delete(index=index_name, id=doc_id)
    except (ESNotFoundError, OSNotFoundError):
        pass


def _search(client, index_name: str, query_body: dict):
    if USE_OPENSEARCH:
        return client.search(index=index_name, body=query_body)
    return client.search(
        index=index_name,
        query=query_body.get("query"),
        highlight=query_body.get("highlight"),
        sort=query_body.get("sort"),
        from_=query_body.get("from", 0),
        size=query_body.get("size", 10),
    )


def ensure_indexes(recreate: bool = False):
    client = get_search_client()

    if recreate:
        if client.indices.exists(index=DOCUMENT_INDEX):
            client.indices.delete(index=DOCUMENT_INDEX)
        if client.indices.exists(index=AUTHOR_INDEX):
            client.indices.delete(index=AUTHOR_INDEX)

    if not client.indices.exists(index=DOCUMENT_INDEX):
        _create_index(
            client,
            DOCUMENT_INDEX,
            {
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
                    "uploaded_by_id": {"type": "keyword"},
                    "visibility": {"type": "keyword"},
                    "shared_user_ids": {"type": "keyword"},
                    "shared_departments": {"type": "keyword"},
                    "created_at": {"type": "date"},
                    "updated_at": {"type": "date"},
                }
            },
        )

    if not client.indices.exists(index=AUTHOR_INDEX):
        _create_index(
            client,
            AUTHOR_INDEX,
            {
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


def extract_text_from_file(doc) -> str:
    if not doc.file:
        return ""
    max_chars = 50000
    max_pdf_pages = 50
    try:
        with doc.file.open("rb") as f:
            if doc.file_type == "pdf":
                reader = PdfReader(f)
                chunks, total_len = [], 0
                for page in reader.pages[:max_pdf_pages]:
                    text = page.extract_text() or ""
                    chunks.append(text)
                    total_len += len(text)
                    if total_len >= max_chars:
                        break
                return "\n".join(chunks)[:max_chars]
            elif doc.file_type == "docx":
                document = docx.Document(f)
                chunks, total_len = [], 0
                for p in document.paragraphs:
                    chunks.append(p.text)
                    total_len += len(p.text)
                    if total_len >= max_chars:
                        break
                return "\n".join(chunks)[:max_chars]
            elif doc.file_type in ("txt", "md", "csv"):
                return f.read(max_chars).decode("utf-8", errors="ignore")
    except Exception as e:
        logger.warning(f"Could not extract text from doc {doc.id}: {e}")
    return ""


def index_document(doc):
    ensure_indexes()
    client = get_search_client()
    content = extract_text_from_file(doc)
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
        "uploaded_by_id": str(doc.uploaded_by_id),
        "visibility": doc.visibility,
        "shared_user_ids": [str(s.shared_with_user_id) for s in shares_qs if s.shared_with_user_id],
        "shared_departments": [s.shared_with_department for s in shares_qs if s.shared_with_department],
        "created_at": doc.created_at.isoformat(),
        "updated_at": doc.updated_at.isoformat(),
    }
    _index_doc(client, DOCUMENT_INDEX, str(doc.id), body)


def delete_document_from_es(doc_id: str):
    _delete_doc(get_search_client(), DOCUMENT_INDEX, str(doc_id))


def _normalize_date_bound(value: str, is_end: bool = False) -> str:
    if len(value) == 10:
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
    current_user=None,
):
    ensure_indexes()
    client = get_search_client()

    if query:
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
        else:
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

    filter_clauses = []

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

    sort_map = {
        "newest": [{"created_at": "desc"}],
        "oldest": [{"created_at": "asc"}],
        "largest": [{"file_size": "desc"}],
        "smallest": [{"file_size": "asc"}],
        "relevance": ["_score", {"created_at": "desc"}],
    }
    sort_clause = sort_map.get(sort_by, sort_map["relevance"])

    query_body = {
        "query": {"bool": {"must": [must_clause], "filter": filter_clauses}},
        "highlight": {
            "fields": {
                "title": {},
                "author_name": {},
                "category_name": {},
                "tags": {},
                "description": {},
                "content": {"fragment_size": 150, "number_of_fragments": 2},
            }
        },
        "sort": sort_clause,
        "from": (page - 1) * page_size,
        "size": page_size,
    }
    resp = _search(client, DOCUMENT_INDEX, query_body)

    total = resp["hits"]["total"]["value"]
    hits = [
        {"id": str(hit["_source"]["id"]), "score": hit["_score"], "highlight": hit.get("highlight", {})}
        for hit in resp["hits"]["hits"]
    ]
    return hits, total


def index_author(author):
    ensure_indexes()
    client = get_search_client()
    body = {
        "id": str(author.id),
        "name": author.name,
        "email": author.email or "",
        "department": author.department,
        "bio": author.bio,
        "created_at": author.created_at.isoformat(),
    }
    _index_doc(client, AUTHOR_INDEX, str(author.id), body)


def delete_author_from_es(author_id: str):
    _delete_doc(get_search_client(), AUTHOR_INDEX, str(author_id))


def search_authors_es(query: str, department: str = None, page: int = 1, page_size: int = 10):
    ensure_indexes()
    client = get_search_client()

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

    query_body = {
        "query": {"bool": {"must": [must_clause], "filter": filter_clauses}},
        "highlight": {
            "fields": {
                "name": {},
                "email": {},
                "department": {},
                "bio": {"fragment_size": 150, "number_of_fragments": 1},
            }
        },
        "from": (page - 1) * page_size,
        "size": page_size,
    }
    resp = _search(client, AUTHOR_INDEX, query_body)

    total = resp["hits"]["total"]["value"]
    hits = [
        {"id": str(hit["_source"]["id"]), "score": hit["_score"], "highlight": hit.get("highlight", {})}
        for hit in resp["hits"]["hits"]
    ]
    return hits, total