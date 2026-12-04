
from django.contrib.auth import get_user_model
from django.db.models import Q

from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter, OrderingFilter

from .permissions import IsProjectOwnerOrManager
from .models import Project, ProjectMembership
from .serializers import (
    ProjectSerializer,
    ProjectMembershipSerializer,
)


User = get_user_model()


class ProjectViewSet(viewsets.ModelViewSet):

    serializer_class = ProjectSerializer

    # Filtering, searching and ordering
    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = ["is_active"]

    search_fields = ["name", "description"]

    ordering_fields = [
        "name",
        "created_at",
        "updated_at",
    ]

    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["list", "retrieve", "create"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [
                IsAuthenticated,
                IsProjectOwnerOrManager,
            ]

        return [permission() for permission in permission_classes]

    def get_queryset(self):
        user = self.request.user

        return Project.objects.filter(
            Q(owner=user) |
            Q(memberships__user=user)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ProjectMembershipViewSet(viewsets.ModelViewSet):

    serializer_class = ProjectMembershipSerializer
    permission_classes = [IsAuthenticated]

    http_method_names = [
        "get",
        "post",
        "patch",
        "delete",
        "head",
        "options",
    ]

    def get_queryset(self):
        project_id = self.kwargs.get("project_pk")
        user = self.request.user

        return ProjectMembership.objects.filter(
            project_id=project_id,
            project__in=Project.objects.filter(
                Q(owner=user) |
                Q(memberships__user=user)
            )
        ).select_related(
            "user",
            "project",
        ).distinct()

    def get_project(self):
        user = self.request.user

        return Project.objects.filter(
            Q(owner=user) |
            Q(memberships__user=user)
        ).distinct().get(
            pk=self.kwargs["project_pk"]
        )

    def perform_create(self, serializer):
        project = self.get_project()
        user = self.request.user

        is_owner = project.owner_id == user.id

        is_manager = project.memberships.filter(
            user=user,
            role="MANAGER",
        ).exists()

        if not (is_owner or is_manager):
            raise ValidationError(
                "Only project owners and managers can add members."
            )

        member = serializer.validated_data["user"]

        if member.id == project.owner_id:
            raise ValidationError(
                "The project owner is already a project member."
            )

        if ProjectMembership.objects.filter(
            project=project,
            user=member,
        ).exists():
            raise ValidationError(
                "This user is already a project member."
            )

        serializer.save(project=project)

    def perform_update(self, serializer):
        membership = self.get_object()
        project = membership.project
        user = self.request.user

        is_owner = project.owner_id == user.id

        is_manager = project.memberships.filter(
            user=user,
            role="MANAGER",
        ).exists()

        if not (is_owner or is_manager):
            raise ValidationError(
                "You cannot manage project memberships."
            )

        if membership.user_id == project.owner_id:
            raise ValidationError(
                "The project owner's membership cannot be changed."
            )

        if not is_owner and membership.role == "MANAGER":
            raise ValidationError(
                "Only the project owner can modify another manager."
            )

        serializer.save(
            project=project,
            user=membership.user,
        )

    def perform_destroy(self, instance):
        project = instance.project
        user = self.request.user

        is_owner = project.owner_id == user.id

        is_manager = project.memberships.filter(
            user=user,
            role="MANAGER",
        ).exists()

        if not (is_owner or is_manager):
            raise ValidationError(
                "You cannot remove project members."
            )

        if instance.user_id == project.owner_id:
            raise ValidationError(
                "The project owner cannot be removed."
            )

        if not is_owner and instance.role == "MANAGER":
            raise ValidationError(
                "Only the project owner can remove another manager."
            )

        instance.delete()
