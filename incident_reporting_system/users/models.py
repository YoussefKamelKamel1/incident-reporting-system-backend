from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

# Custom User Manager
class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        """
        Creates and returns a regular user with an email and password.
        """
        if not email:
            raise ValueError('The Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Creates and returns a superuser with an email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('security_official', 'Security Official'),
        ('admin', 'Admin'),
    ]

    email = models.EmailField(unique=True)  # Campus email (aiu)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    settings = models.JSONField(default=dict, blank=True)  # User preferences/settings
    activity = models.JSONField(default=dict, blank=True)  # User activity logs
    num_reports_pending = models.IntegerField(default=0)
    num_reports_reviewed = models.IntegerField(default=0)
    num_reports_resolved = models.IntegerField(default=0)

    # Extra field for students
    credibility_score = models.FloatField(default=0.0, blank=True, null=True)
    # New field for profile picture
    profile_picture = models.ImageField(upload_to='', null=True, blank=True)

    # Removed 'username' and using 'email' as the unique identifier
    username = None  # No username field in this model

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['role']  # Only 'role' is required for creating a user

    objects = CustomUserManager()  # Set the custom manager

    def __str__(self):
        return f"{self.email} ({self.role})"