from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.documents.controllers.author_controller import (
    AuthorController,
    AuthorSearchController,
    GlobalSearchController,
)
from apps.documents.controllers.document_controller import (
    DocumentController,
    FavoriteController,
    DocumentSearchController,
)

router = DefaultRouter(trailing_slash=False)
router.register("authors", AuthorController, basename="author")
router.register("documents", DocumentController, basename="document")

urlpatterns = [
    path("search", GlobalSearchController.as_view(), name="global-search"),
    path("authors/search", AuthorSearchController.as_view(), name="author-search"),
    path("documents/search", DocumentSearchController.as_view(), name="document-search"),
    path("favorites", FavoriteController.as_view(), name="favorite-list"),
    path("", include(router.urls)),
]