
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from projects.models import Project, ProjectMembership
from .models import Task, Comment

User = get_user_model()


class TaskAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="taskowner",
            email="taskowner@example.com",
            password="TestPassword123!"
        )

        self.member = User.objects.create_user(
            username="taskmember",
            email="taskmember@example.com",
            password="TestPassword123!"
        )

        self.project = Project.objects.create(
            name="Task Test Project",
            description="Testing tasks",
            owner=self.owner
        )

        ProjectMembership.objects.create(
            project=self.project,
            user=self.member,
            role="MEMBER"
        )

    def test_owner_can_create_task(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            "/api/v1/tasks/",
            {
                "title": "Test Task",
                "description": "Testing task creation",
                "project": self.project.id,
                "assigned_to": self.member.id,
                "status": "TODO",
                "priority": "HIGH"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Task.objects.filter(title="Test Task").exists()
        )

    def test_member_cannot_create_task(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            "/api/v1/tasks/",
            {
                "title": "Unauthorized Task",
                "description": "Member should not create this",
                "project": self.project.id,
                "status": "TODO",
                "priority": "MEDIUM"
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_member_can_view_project_tasks(self):
        Task.objects.create(
            title="Visible Task",
            project=self.project,
            created_by=self.owner,
            assigned_to=self.member
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get("/api/v1/tasks/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_my_tasks_endpoint(self):
        Task.objects.create(
            title="My Assigned Task",
            project=self.project,
            created_by=self.owner,
            assigned_to=self.member
        )

        self.client.force_authenticate(user=self.member)

        response = self.client.get("/api/v1/tasks/my_tasks/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)


class CommentAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="commentowner",
            email="commentowner@example.com",
            password="TestPassword123!"
        )

        self.member = User.objects.create_user(
            username="commentmember",
            email="commentmember@example.com",
            password="TestPassword123!"
        )

        self.project = Project.objects.create(
            name="Comment Test Project",
            description="Testing comments",
            owner=self.owner
        )

        ProjectMembership.objects.create(
            project=self.project,
            user=self.member,
            role="MEMBER"
        )

        self.task = Task.objects.create(
            title="Comment Test Task",
            project=self.project,
            created_by=self.owner,
            assigned_to=self.member
        )

    def test_member_can_create_comment(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.post(
            "/api/v1/comments/",
            {
                "task": self.task.id,
                "content": "This is a test comment."
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Comment.objects.filter(
                task=self.task,
                user=self.member
            ).exists()
        )

    def test_user_can_view_project_comments(self):
        Comment.objects.create(
            task=self.task,
            user=self.member,
            content="Visible comment"
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.get("/api/v1/comments/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_user_cannot_edit_another_users_comment(self):
        comment = Comment.objects.create(
            task=self.task,
            user=self.member,
            content="Original comment"
        )

        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/v1/comments/{comment.id}/",
            {"content": "Unauthorized edit"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
