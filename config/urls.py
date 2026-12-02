from django.contrib import admin
from django.urls import include, path

from bookings.views import SessionSeatsView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/sessions/<int:pk>/seats/", SessionSeatsView.as_view()),
    path("api/auth/", include("users.urls")),
    path("api/payments/", include("payments.urls")),
    path("api/", include("movies.urls")),
    path("api/", include("catalog.urls")),
    path("api/bookings/", include("bookings.urls")),
    path("api/bookings/", include("tickets.urls")),
]
