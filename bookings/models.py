from django.contrib.auth.models import User
from django.db import models


class Booking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey("catalog.Session", on_delete=models.CASCADE)
    row = models.PositiveSmallIntegerField()
    seat = models.PositiveSmallIntegerField()
    is_paid = models.BooleanField(default=False)
    card = models.ForeignKey(
        "payments.Card", on_delete=models.SET_NULL, null=True, blank=True
    )
    ticket_code = models.CharField(max_length=36, blank=True)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.session} ряд {self.row} місце {self.seat}"
