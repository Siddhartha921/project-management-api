
from django.contrib import admin
from django.urls import path, include

from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from notifications.views import NotificationViewSet


# Notification router
router = DefaultRouter()

router.register(
    "notifications",
    NotificationViewSet,
    basename="notification",
)


urlpatterns = [
    # Django Admin
    path("admin/", admin.site.urls),

    # User authentication
    path("api/auth/", include("accounts.urls")),

    # JWT authentication
    path(
        "api/token/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),

    path(
        "api/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),

    # API documentation
    path(
        "api/schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),

    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),

    # Versioned API - v1
    path(
        "api/<str:version>/",
        include("projects.urls"),
    ),

    path(
        "api/<str:version>/",
        include(router.urls),
    ),

    # Legacy API URLs - backward compatibility
    path(
        "api/",
        include("projects.urls"),
    ),

    path(
        "api/",
        include(router.urls),
    ),
]
