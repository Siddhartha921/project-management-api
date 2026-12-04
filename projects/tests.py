
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Project, ProjectMembership

User = get_user_model()


class ProjectAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="projectowner",
            email="owner@example.com",
            password="TestPassword123!"
        )

        self.member = User.objects.create_user(
            username="projectmember",
            email="member@example.com",
            password="TestPassword123!"
        )

        self.project = Project.objects.create(
            name="Test Project",
            description="Project for automated testing",
            owner=self.owner
        )

        ProjectMembership.objects.create(
            project=self.project,
            user=self.member,
            role="MEMBER"
        )

    def test_project_creation(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            "/api/v1/projects/",
            {
                "name": "New Project",
                "description": "Created through API"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Project.objects.filter(name="New Project").exists()
        )

    def test_project_list_for_member(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.get("/api/v1/projects/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_member_cannot_update_project(self):
        self.client.force_authenticate(user=self.member)

        response = self.client.patch(
            f"/api/v1/projects/{self.project.id}/",
            {"name": "Unauthorized Update"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_owner_can_update_project(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            f"/api/v1/projects/{self.project.id}/",
            {"name": "Updated Project"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, "Updated Project")
