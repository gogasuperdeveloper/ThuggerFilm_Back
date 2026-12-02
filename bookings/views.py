from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Session

from .models import Booking
from .serializers import BookingCreateSerializer


class BookingCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = BookingCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        session = Session.objects.filter(id=data["session"]).first()
        if session is None:
            return Response(
                {"detail": "Сеанс не знайдено"}, status=status.HTTP_404_NOT_FOUND
            )
        hall = session.hall
        if data["row"] > hall.rows or data["seat"] > hall.seats_per_row:
            return Response(
                {"detail": "Такого місця в залі немає"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if Booking.objects.filter(
            session=session, row=data["row"], seat=data["seat"]
        ).exists():
            return Response(
                {"detail": "Місце вже заброньоване"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking = Booking.objects.create(
            user=request.user,
            session=session,
            row=data["row"],
            seat=data["seat"],
        )
        return Response(
            {
                "id": booking.id,
                "session": session.id,
                "row": booking.row,
                "seat": booking.seat,
                "price": session.price,
                "is_paid": booking.is_paid,
            },
            status=status.HTTP_201_CREATED,
        )


class SessionSeatsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        session = Session.objects.filter(id=pk).first()
        if session is None:
            return Response(
                {"detail": "Сеанс не знайдено"}, status=status.HTTP_404_NOT_FOUND
            )
        taken = [
            {"row": booking.row, "seat": booking.seat}
            for booking in Booking.objects.filter(session=session)
        ]
        return Response(
            {
                "rows": session.hall.rows,
                "seats_per_row": session.hall.seats_per_row,
                "taken": taken,
            }
        )
