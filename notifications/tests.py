
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from projects.models import Project
from tasks.models import Task
from .models import Notification

User = get_user_model()


class NotificationAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="notificationowner",
            email="notificationowner@example.com",
            password="TestPassword123!"
        )

        self.recipient = User.objects.create_user(
            username="notificationuser",
            email="notificationuser@example.com",
            password="TestPassword123!"
        )

        self.other_user = User.objects.create_user(
            username="othernotificationuser",
            email="other@example.com",
            password="TestPassword123!"
        )

        self.project = Project.objects.create(
            name="Notification Test Project",
            description="Testing notifications",
            owner=self.owner
        )

        self.task = Task.objects.create(
            title="Notification Test Task",
            project=self.project,
            created_by=self.owner,
            assigned_to=self.recipient
        )

        self.notification = Notification.objects.create(
            recipient=self.recipient,
            task=self.task,
            notification_type="TASK_ASSIGNED",
            message="You have been assigned a task."
        )

    def test_user_can_view_own_notifications(self):
        self.client.force_authenticate(user=self.recipient)

        response = self.client.get("/api/v1/notifications/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_cannot_view_another_users_notifications(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.get("/api/v1/notifications/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)

    def test_user_can_mark_notification_as_read(self):
        self.client.force_authenticate(user=self.recipient)

        response = self.client.patch(
            f"/api/v1/notifications/{self.notification.id}/",
            {"is_read": True},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_user_cannot_mark_another_users_notification_as_read(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            f"/api/v1/notifications/{self.notification.id}/",
            {"is_read": True},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
