from rest_framework import serializers


class BookingCreateSerializer(serializers.Serializer):
    session = serializers.IntegerField()
    row = serializers.IntegerField(min_value=1)
    seat = serializers.IntegerField(min_value=1)
    