from rest_framework import serializers

from bookings.models import Booking


class PaySerializer(serializers.Serializer):
    card_number = serializers.CharField(max_length=16)
    expiry_month = serializers.IntegerField(min_value=1, max_value=12)
    expiry_year = serializers.IntegerField(min_value=2000)


class VerifySerializer(serializers.Serializer):
    ticket_code = serializers.CharField(max_length=36)


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "id",
            "session",
            "row",
            "seat",
            "is_paid",
            "ticket_code",
            "is_used",
            "created_at",
        ]
