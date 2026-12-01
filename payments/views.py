from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import ChargeSerializer
from .services import PaymentError, charge_card


class ChargeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChargeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            card = charge_card(
                data["card_number"],
                data["expiry_month"],
                data["expiry_year"],
                data["amount"],
            )
        except PaymentError as error:
            return Response({"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"balance": card.balance}, status=status.HTTP_200_OK)
