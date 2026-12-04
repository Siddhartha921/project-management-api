
from rest_framework.permissions import BasePermission


class IsProjectOwnerOrManager(BasePermission):

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        project = getattr(obj, "project", obj)
        user = request.user

        if project.owner_id == user.id:
            return True

        return project.memberships.filter(
            user=user,
            role="MANAGER",
        ).exists()
