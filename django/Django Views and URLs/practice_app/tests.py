from django.test import TestCase
from django.urls import reverse


class BasicViewsAndURLsTests(TestCase):
    def test_home(self):
        response = self.client.get(reverse("practice:home"))
        self.assertEqual(response.status_code, 200)

    def test_hello(self):
        response = self.client.get(reverse("practice:hello"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello, Django!")

    def test_about(self):
        response = self.client.get(reverse("practice:about"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "About Page")

    def test_greet(self):
        response = self.client.get(reverse("practice:greet", args=["Alice"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello, Alice!")

    def test_user_detail(self):
        response = self.client.get(reverse("practice:user-detail", args=[10]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "User ID: 10")

    def test_search(self):
        response = self.client.get(reverse("practice:search") + "?q=django")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You searched for: django")

    def test_json_data(self):
        response = self.client.get(reverse("practice:json"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_go_home_redirect(self):
        response = self.client.get(reverse("practice:go-home"))
        self.assertRedirects(response, reverse("practice:home"))

    def test_simple_cbv(self):
        response = self.client.get(reverse("practice:cbv"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hello from a basic Class-Based View!")
