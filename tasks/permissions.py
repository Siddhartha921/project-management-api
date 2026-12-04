from rest_framework.permissions import BasePermission

class IsProjectManagerOrOwner(BasePermission):

    def has_object_permission(self, request, view, obj):

        project = obj.project
        user = request.user

        is_owner = project.owner_id == user.id

        is_manager = project.memberships.filter(
            user=user,
            role="MANAGER"
        ).exists()

        if request.method in ["GET", "HEAD", "OPTIONS"]:
            is_member = project.memberships.filter(
                user=user
            ).exists()

            return is_owner or is_member
        
        return is_owner or is_manager