from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Task
        fields = ['id', 'title', 'description', 'status', 'priority', "due_date", 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("title can't be blank.")
        return value.strip()