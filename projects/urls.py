
from rest_framework.routers import DefaultRouter

from .views import ProjectViewSet, ProjectMembershipViewSet
from tasks.views import TaskViewSet
from tasks.comment_views import CommentViewSet


router = DefaultRouter()

router.register(
    "projects",
    ProjectViewSet,
    basename="project",
)

router.register(
    "projects/(?P<project_pk>[^/.]+)/members",
    ProjectMembershipViewSet,
    basename="project-members",
)

router.register(
    "tasks",
    TaskViewSet,
    basename="task",
)

router.register(
    "comments",
    CommentViewSet,
    basename="comment",
)

urlpatterns = router.urls
