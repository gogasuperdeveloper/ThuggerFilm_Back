from django.db import models


class Card(models.Model):
    number = models.CharField(max_length=16, unique=True)
    holder = models.CharField(max_length=100)
    expiry_month = models.PositiveSmallIntegerField()
    expiry_year = models.PositiveSmallIntegerField()
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.holder} ****{self.number[-4:]}"
