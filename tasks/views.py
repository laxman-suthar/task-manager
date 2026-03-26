from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset         = Task.objects.all()
    serializer_class = TaskSerializer
    filter_backends  = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'priority']
    ordering_fields  = ['created_at', 'due_date', 'priority']

    #completed
    @action(detail=True,methods=['patch'],url_path='complete')
    def complete(self, request, pk=None):
        task = self.get_object()
        task.status = 'completed'
        task.save()
        return Response(TaskSerializer(task).data)

    # reverse of completed
    @action(detail=True,methods=['patch'],  url_path='incomplete')
    def incomplete(self, request, pk=None):
        task = self.get_object()
        task.status = 'pending'
        task.save()
        return  Response(TaskSerializer(task).data)

