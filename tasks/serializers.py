
from rest_framework import serializers

from .models import Task, Comment


class TaskSerializer(serializers.ModelSerializer):
    assigned_user_details = serializers.SerializerMethodField()
    created_by_details = serializers.SerializerMethodField()
    project_name = serializers.CharField(
        source="project.name",
        read_only=True,
    )

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "project",
            "project_name",
            "assigned_to",
            "assigned_user_details",
            "created_by",
            "created_by_details",
            "status",
            "priority",
            "due_date",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "created_by_details",
            "created_at",
            "updated_at",
        ]

    def get_assigned_user_details(self, obj):
        if obj.assigned_to:
            return {
                "id": obj.assigned_to.id,
                "username": obj.assigned_to.username,
                "email": obj.assigned_to.email,
                "role": obj.assigned_to.role,
            }
        return None

    def get_created_by_details(self, obj):
        return {
            "id": obj.created_by.id,
            "username": obj.created_by.username,
            "email": obj.created_by.email,
            "role": obj.created_by.role,
        }

    def validate(self, attrs):
        request = self.context.get("request")
        if not request:
            return attrs

        user = request.user
        project = attrs.get(
            "project",
            self.instance.project if self.instance else None,
        )

        if project:
            is_owner = project.owner_id == user.id
            is_member = project.memberships.filter(user=user).exists()

            if not (is_owner or is_member):
                raise serializers.ValidationError(
                    "You must belong to this project to manage its tasks."
                )

        if "assigned_to" in attrs:
            assigned_user = attrs["assigned_to"]

            if assigned_user and project:
                is_owner = project.owner_id == assigned_user.id
                is_member = project.memberships.filter(
                    user=assigned_user
                ).exists()

                if not (is_owner or is_member):
                    raise serializers.ValidationError({
                        "assigned_to": (
                            "The assigned user must belong to this project."
                        )
                    })

        return attrs


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:
        model = Comment
        fields = [
            "id",
            "task",
            "user",
            "username",
            "content",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "task",
            "user",
            "username",
            "created_at",
            "updated_at",
        ]
