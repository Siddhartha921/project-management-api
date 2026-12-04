
from django.db.models import Q

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Task
from .serializers import TaskSerializer
from .permissions import IsProjectManagerOrOwner

from notifications.models import Notification


class TaskViewSet(viewsets.ModelViewSet):

    serializer_class = TaskSerializer

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = [
        "status",
        "priority",
        "project",
        "assigned_to",
    ]

    search_fields = [
        "title",
        "description",
    ]

    ordering_fields = [
        "title",
        "created_at",
        "updated_at",
        "due_date",
        "priority",
        "status",
    ]

    ordering = ["-created_at"]

    def get_permissions(self):

        if self.action in ["list", "retrieve", "my_tasks"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [
                IsAuthenticated,
                IsProjectManagerOrOwner,
            ]

        return [permission() for permission in permission_classes]

    def get_queryset(self):

        user = self.request.user

        return Task.objects.filter(
            Q(project__owner=user) |
            Q(project__memberships__user=user)
        ).distinct()

    # Get tasks assigned to the logged-in user
    @action(
        detail=False,
        methods=["get"],
        url_path="my_tasks",
    )
    def my_tasks(self, request, *args, **kwargs):

        tasks = self.get_queryset().filter(
            assigned_to=request.user
        ).select_related(
            "project",
            "assigned_to",
            "created_by",
        )

        page = self.paginate_queryset(tasks)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(tasks, many=True)

        return Response(serializer.data)

    # Create task and notify assigned user
    def perform_create(self, serializer):

        project = serializer.validated_data["project"]
        user = self.request.user

        is_owner = project.owner_id == user.id

        is_manager = project.memberships.filter(
            user=user,
            role="MANAGER",
        ).exists()

        if not (is_owner or is_manager):
            raise PermissionDenied(
                "Only project owners and managers can create tasks."
            )

        task = serializer.save(created_by=user)

        if task.assigned_to and task.assigned_to_id != user.id:

            Notification.objects.create(
                recipient=task.assigned_to,
                task=task,
                notification_type="TASK_ASSIGNED",
                message=f"You have been assigned to task: {task.title}",
            )

    # Update task and generate notifications
    def perform_update(self, serializer):

        old_task = self.get_object()

        old_assigned_to_id = old_task.assigned_to_id
        old_status = old_task.status

        task = serializer.save()

        user = self.request.user

        # Notify when task assignment changes
        if (
            task.assigned_to_id
            and task.assigned_to_id != old_assigned_to_id
            and task.assigned_to_id != user.id
        ):

            Notification.objects.create(
                recipient=task.assigned_to,
                task=task,
                notification_type="TASK_ASSIGNED",
                message=f"You have been assigned to task: {task.title}",
            )

        # Notify when task status changes
        if task.status != old_status:

            recipients = {
                task.created_by_id,
                task.assigned_to_id,
            }

            recipients.discard(None)
            recipients.discard(user.id)

            for recipient_id in recipients:

                Notification.objects.create(
                    recipient_id=recipient_id,
                    task=task,
                    notification_type="STATUS_CHANGED",
                    message=(
                        f"Task '{task.title}' status changed "
                        f"from {old_status} to {task.status}."
                    ),
                )
