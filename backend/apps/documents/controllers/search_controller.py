from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.documents.models import SavedSearch
from apps.documents.serializers.saved_search_serializer import SavedSearchSerializer
from apps.documents.services.search_history_service import SearchHistoryService


class SavedSearchController(viewsets.ModelViewSet):
    serializer_class = SavedSearchSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SearchHistoryController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        limit = min(15, max(1, int(request.query_params.get("limit", 10))))
        history = SearchHistoryService.get_history(request.user.id, limit=limit)
        return Response({"history": history})

    def delete(self, request):
        q = request.query_params.get("q")
        if q:
            SearchHistoryService.delete_item(request.user.id, q)
            return Response({"message": "Đã xóa từ khóa khỏi lịch sử tìm kiếm."}, status=status.HTTP_200_OK)
        SearchHistoryService.clear_history(request.user.id)
        return Response({"message": "Đã xóa toàn bộ lịch sử tìm kiếm."}, status=status.HTTP_200_OK)