from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Count, F, Q


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    # Task 3: fixes N+1. JOINs category and organizer, prefetches attendees
    def with_details(self):
        return (
            self.select_related("category", "organizer")
            .prefetch_related("attendees")
            .annotate(attendee_count=Count("attendees"))
            .order_by("id")
        )

    def active(self):
        return self.filter(is_active=True).with_details()

    # Task 3: Q object (OR)
    def cheap_or_webdev(self):
        return self.filter(Q(price__lt=50) | Q(category__slug="webdev"))

    # Task 3: F expression (compare two columns)
    def overbooked(self):
        return self.annotate(attendee_count=Count("attendees")).filter(
            attendee_count__gt=F("max_capacity")
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="events")
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organized_events"
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="attending_events"
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    max_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    start_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    objects = EventQuerySet.as_manager()

    def __str__(self):
        return self.title