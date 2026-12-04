
from rest_framework import serializers

from .models import Project, ProjectMembership
from accounts.serializers import UserProfileSerializer


class ProjectMembershipSerializer(serializers.ModelSerializer):

    user_details = UserProfileSerializer(
        source="user",
        read_only=True,
    )

    class Meta:
        model = ProjectMembership

        fields = [
            "id",
            "user",
            "user_details",
            "role",
            "joined_at",
        ]

        read_only_fields = [
            "id",
            "joined_at",
        ]


class ProjectSerializer(serializers.ModelSerializer):

    owner_details = UserProfileSerializer(
        source="owner",
        read_only=True,
    )

    memberships = ProjectMembershipSerializer(
        many=True,
        read_only=True,
    )

    class Meta:
        model = Project

        fields = [
            "id",
            "name",
            "description",
            "owner",
            "owner_details",
            "memberships",
            "created_at",
            "updated_at",
            "is_active",
        ]

        read_only_fields = [
            "id",
            "owner",
            "owner_details",
            "memberships",
            "created_at",
            "updated_at",
        ]
