
from django.db.models import Q

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Comment, Task
from .serializers import CommentSerializer


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = [
        "get", "post", "patch", "delete", "head", "options"
    ]

    def get_queryset(self):
        user = self.request.user

        return Comment.objects.filter(
            Q(task__project__owner=user) |
            Q(task__project__memberships__user=user)
        ).select_related("user", "task").distinct()

    def perform_create(self, serializer):
        task_id = self.request.data.get("task")

        try:
            task = Task.objects.get(
                pk=task_id
            )
        except (Task.DoesNotExist, ValueError, TypeError):
            raise PermissionDenied("Invalid task.")

        user = self.request.user

        is_owner = task.project.owner_id == user.id
        is_member = task.project.memberships.filter(
            user=user
        ).exists()

        if not (is_owner or is_member):
            raise PermissionDenied(
                "You must belong to this project to comment."
            )

        serializer.save(task=task, user=user)

    def perform_update(self, serializer):
        comment = self.get_object()

        if comment.user_id != self.request.user.id:
            raise PermissionDenied(
                "You can only edit your own comments."
            )

        serializer.save(
            task=comment.task,
            user=comment.user,
        )

    def perform_destroy(self, instance):
        if instance.user_id != self.request.user.id:
            raise PermissionDenied(
                "You can only delete your own comments."
            )

        instance.delete()
