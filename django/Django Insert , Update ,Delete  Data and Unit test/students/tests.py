import json

from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from students.models import Student


class StudentCRUDTests(TestCase):
    """Unit tests covering ORM Insert, Update, Delete, and model constraints."""

    def setUp(self) -> None:
        self.alice = Student.objects.create(
            name="Alice",
            email="alice@example.com",
            age=20,
        )
        self.bob = Student.objects.create(
            name="Bob",
            email="bob@example.com",
            age=22,
        )

    def test_str_representation(self) -> None:
        self.assertEqual(str(self.alice), "Alice (alice@example.com)")

    def test_insert_student(self) -> None:
        charlie = Student.objects.create(
            name="Charlie",
            email="charlie@example.com",
            age=21,
        )
        self.assertEqual(Student.objects.count(), 3)
        self.assertEqual(charlie.name, "Charlie")
        self.assertEqual(charlie.age, 21)

    def test_update_student_with_save(self) -> None:
        self.alice.age = 21
        self.alice.save(update_fields=["age"])

        self.alice.refresh_from_db()
        self.assertEqual(self.alice.age, 21)

    def test_bulk_update_with_queryset(self) -> None:
        updated = Student.objects.filter(age__gte=20).update(age=25)
        self.assertEqual(updated, 2)

        self.alice.refresh_from_db()
        self.bob.refresh_from_db()
        self.assertEqual(self.alice.age, 25)
        self.assertEqual(self.bob.age, 25)

    def test_delete_single_student(self) -> None:
        self.alice.delete()
        self.assertEqual(Student.objects.count(), 1)
        self.assertFalse(Student.objects.filter(email="alice@example.com").exists())

    def test_delete_with_queryset(self) -> None:
        deleted_count, _ = Student.objects.filter(name="Bob").delete()
        self.assertEqual(deleted_count, 1)
        self.assertEqual(Student.objects.count(), 1)

    def test_unique_email_constraint(self) -> None:
        with self.assertRaises(IntegrityError):
            Student.objects.create(
                name="Duplicate Alice",
                email="alice@example.com",
                age=30,
            )


class StudentViewTests(TestCase):
    """Unit tests covering HTTP CRUD endpoints via Django test Client."""

    def setUp(self) -> None:
        self.alice = Student.objects.create(
            name="Alice",
            email="alice@example.com",
            age=20,
        )

    def test_student_list_view(self) -> None:
        response = self.client.get(reverse("students:list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["students"]), 1)

    def test_student_create_view(self) -> None:
        response = self.client.post(
            reverse("students:create"),
            data=json.dumps({"name": "Bob", "email": "bob@example.com", "age": 22}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Student.objects.count(), 2)

    def test_student_update_view(self) -> None:
        response = self.client.post(
            reverse("students:update", args=[self.alice.pk]),
            data=json.dumps({"age": 24}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.age, 24)

    def test_student_delete_view(self) -> None:
        response = self.client.post(reverse("students:delete", args=[self.alice.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Student.objects.count(), 0)


class StudentDashboardUITests(TestCase):
    """Unit tests covering the HTML dashboard CRUD flows."""

    def setUp(self) -> None:
        self.alice = Student.objects.create(
            name="Alice",
            email="alice@example.com",
            age=20,
        )

    def test_dashboard_renders_students(self) -> None:
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Alice")

    def test_dashboard_creates_student(self) -> None:
        response = self.client.post(
            reverse("home"),
            {"name": "Bob", "email": "bob@example.com", "age": "22"},
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(Student.objects.count(), 2)

    def test_dashboard_updates_student(self) -> None:
        response = self.client.post(
            reverse("home"),
            {
                "student_id": self.alice.pk,
                "name": "Alice Updated",
                "email": "alice@example.com",
                "age": "23",
            },
        )
        self.assertRedirects(response, reverse("home"))
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.name, "Alice Updated")
        self.assertEqual(self.alice.age, 23)

    def test_dashboard_deletes_student(self) -> None:
        response = self.client.post(
            reverse("students:ui_delete", args=[self.alice.pk])
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(Student.objects.count(), 0)

