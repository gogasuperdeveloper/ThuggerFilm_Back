import uuid

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from bookings.models import Booking
from payments.services import PaymentError, charge_card, refund_card

from .serializers import PaySerializer, TicketSerializer, VerifySerializer


class PayBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)
        if booking.is_paid:
            return Response(
                {"detail": "Бронювання вже оплачено"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = PaySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        with transaction.atomic():
            try:
                card = charge_card(
                    data["card_number"],
                    data["expiry_month"],
                    data["expiry_year"],
                    booking.session.price,
                )
            except PaymentError as error:
                return Response(
                    {"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST
                )
            booking.is_paid = True
            booking.card = card
            booking.ticket_code = str(uuid.uuid4())
            booking.save()
        return Response(TicketSerializer(booking).data, status=status.HTTP_200_OK)


class MyBookingsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TicketSerializer

    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by("-created_at")


class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)
        if booking.is_used:
            return Response(
                {"detail": "Квиток вже використано"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if booking.session.starts_at <= timezone.now():
            return Response(
                {"detail": "Сеанс уже розпочався"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        refunded = None
        with transaction.atomic():
            if booking.is_paid:
                if booking.card is None:
                    return Response(
                        {"detail": "Картку не знайдено, повернення неможливе"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                try:
                    refund_card(booking.card, booking.session.price)
                except PaymentError as error:
                    return Response(
                        {"detail": str(error)}, status=status.HTTP_400_BAD_REQUEST
                    )
                refunded = booking.session.price
            booking.delete()
        return Response(
            {"detail": "Бронювання скасовано", "refunded": refunded},
            status=status.HTTP_200_OK,
        )


class VerifyTicketView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        serializer = VerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        code = serializer.validated_data["ticket_code"]
        booking = Booking.objects.filter(ticket_code=code, is_paid=True).first()
        if booking is None:
            return Response(
                {"detail": "Квиток не знайдено"}, status=status.HTTP_404_NOT_FOUND
            )
        if booking.is_used:
            return Response(
                {"detail": "Квиток вже використано"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking.is_used = True
        booking.save()
        return Response(
            {"row": booking.row, "seat": booking.seat, "session": booking.session_id},
            status=status.HTTP_200_OK,
        )
