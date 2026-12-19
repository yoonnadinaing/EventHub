from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class CustomUserManager(BaseUserManager):
    """Needed because we removed the username field."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    username = None
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


# ---------- Task 3: custom manager (optimized queries) ----------
class EventManager(models.Manager):
    def active_with_details(self):
        return (
            self.filter(is_active=True)
            .select_related('category', 'organizer')
            .prefetch_related('attendees')
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    max_capacity = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    organizer = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='organized_events'
    )
    attendees = models.ManyToManyField(
        CustomUser, related_name='registered_events', blank=True
    )

    objects = EventManager()

    def __str__(self):
        return self.title
