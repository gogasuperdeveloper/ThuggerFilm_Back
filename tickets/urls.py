from django.urls import path

from .views import MyBookingsView, PayBookingView

urlpatterns = [
    path("my/", MyBookingsView.as_view(), name="my-bookings"),
    path("<int:pk>/pay/", PayBookingView.as_view(), name="pay-booking"),
]
