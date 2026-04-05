from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    """Custom user model with role_based access by extending django's AbstractUser"""
    
    class Role(models.TextChoices):
        VIEWER = 'viewer', 'Viewer'
        ANALYST = 'analyst', 'Analyst'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VIEWER,
    )

    def __str__(self):
        return f"{self.username} ({self.role})"

    # What each role can do:
    @property
    def is_viewer(self):
        return self.role == self.Role.VIEWER

    @property
    def is_analyst(self):
        return self.role == self.Role.ANALYST

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN