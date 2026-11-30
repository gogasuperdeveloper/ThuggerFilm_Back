from decimal import Decimal

from rest_framework import serializers


class ChargeSerializer(serializers.Serializer):
    card_number = serializers.CharField(max_length=16)
    expiry_month = serializers.IntegerField(min_value=1, max_value=12)
    expiry_year = serializers.IntegerField(min_value=2000)
    amount = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal("0.01")
    )
