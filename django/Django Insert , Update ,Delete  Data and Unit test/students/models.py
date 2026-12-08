from django.db import models


class Student(models.Model):
    """Initial model for practicing Insert, Update, and Delete."""

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    age = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.email})"
