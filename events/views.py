from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.order_by("id")
    serializer_class = CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer

    def get_queryset(self):
        # list shows active events only; other actions can reach any event
        if self.action != "list":
            return Event.objects.with_details()

        queryset = Event.objects.active()
        params = self.request.query_params

        if params.get("category"):
            queryset = queryset.filter(category__slug=params["category"])
        if params.get("search"):
            queryset = queryset.filter(title__icontains=params["search"])
        if params.get("max_price"):
            field = serializers.DecimalField(max_digits=8, decimal_places=2)
            try:
                max_price = field.run_validation(params["max_price"])
            except serializers.ValidationError as error:
                raise serializers.ValidationError({"max_price": error.detail})
            queryset = queryset.filter(price__lte=max_price)
        return queryset

    # GET /api/events/deals/
    @action(detail=False)
    def deals(self, request):
        events = Event.objects.with_details().cheap_or_webdev()
        return Response(self.get_serializer(events, many=True).data)

    # GET /api/events/overbooked/
    @action(detail=False)
    def overbooked(self, request):
        events = (
            Event.objects.overbooked()
            .select_related("category", "organizer")
            .prefetch_related("attendees")
            .order_by("id")
        )
        return Response(self.get_serializer(events, many=True).data)