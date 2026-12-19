from rest_framework import serializers

from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    category_detail = CategorySerializer(source="category", read_only=True)
    organizer_email = serializers.EmailField(source="organizer.email", read_only=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "category", "category_detail",
            "organizer", "organizer_email", "attendees", "attendee_count",
            "price", "max_capacity", "start_date", "is_active",
        ]
        extra_kwargs = {"attendees": {"required": False}}

    def get_attendee_count(self, obj):
        return len(obj.attendees.all())