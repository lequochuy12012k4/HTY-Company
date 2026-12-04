from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.documents.controllers.author_controller import (
    AuthorController,
    AuthorSearchController,
    GlobalSearchController,
)
from apps.documents.controllers.category_tag_controller import CategoryController, TagController
from apps.documents.controllers.document_controller import (
    DocumentController,
    FavoriteController,
    DocumentSearchController,
)
from apps.documents.controllers.search_controller import (
    SavedSearchController,
    SearchHistoryController,
)
from apps.documents.controllers.collaboration_controller import (
    DocumentShareListCreateController,
    DocumentShareDetailController,
    DocumentCommentListCreateController,
    DocumentCommentDetailController,
    PublicShareManageController,
    PublicShareRevokeController,
    PublicShareAccessController,
)
from apps.documents.controllers.bulk_controller import (
    BulkDeleteController,
    BulkMoveController,
    BulkTagController,
    BulkShareController,
    BulkDownloadZipController,
    DocumentExportController,
)
router = DefaultRouter(trailing_slash=False)
router.register("authors", AuthorController, basename="author")
router.register("categories", CategoryController, basename="category")
router.register("tags", TagController, basename="tag")
router.register("saved-searches", SavedSearchController, basename="saved-search")
router.register("documents", DocumentController, basename="document")

urlpatterns = [
    path("search/history", SearchHistoryController.as_view(), name="search-history"),
    path("search", GlobalSearchController.as_view(), name="global-search"),
    path("authors/search", AuthorSearchController.as_view(), name="author-search"),
    path("documents/search", DocumentSearchController.as_view(), name="document-search"),
    path("favorites", FavoriteController.as_view(), name="favorite-list"),

    # Giai đoạn B: Chia sẻ nội bộ, Bình luận & Link chia sẻ công khai
    path("documents/<uuid:doc_id>/shares", DocumentShareListCreateController.as_view()),
    path("documents/<uuid:doc_id>/shares/<uuid:share_id>", DocumentShareDetailController.as_view()),
    path("documents/<uuid:doc_id>/comments", DocumentCommentListCreateController.as_view()),
    path("documents/<uuid:doc_id>/comments/<uuid:comment_id>", DocumentCommentDetailController.as_view()),
    path("documents/<uuid:doc_id>/public-links", PublicShareManageController.as_view()),
    path("documents/<uuid:doc_id>/public-links/<uuid:link_id>", PublicShareRevokeController.as_view()),
    path("public/share/<str:token>", PublicShareAccessController.as_view()),
    path("documents/bulk/delete", BulkDeleteController.as_view()),
    path("documents/bulk/move", BulkMoveController.as_view()),
    path("documents/bulk/tag", BulkTagController.as_view()),
    path("documents/bulk/share", BulkShareController.as_view()),
    path("documents/bulk/download", BulkDownloadZipController.as_view()),
    path("documents/export", DocumentExportController.as_view()),
    path("", include(router.urls)),
]