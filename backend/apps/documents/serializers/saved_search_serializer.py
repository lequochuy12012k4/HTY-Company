from rest_framework import serializers
from apps.documents.models import SavedSearch


class SavedSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedSearch
        fields = ("id", "name", "query", "filters", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_filters(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("filters phải là một object JSON.")
        return value