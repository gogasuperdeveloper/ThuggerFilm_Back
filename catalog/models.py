from django.db import models


class Hall(models.Model):
    name = models.CharField(max_length=100)
    rows = models.PositiveSmallIntegerField()
    seats_per_row = models.PositiveSmallIntegerField()

    def __str__(self):
        return self.name


class Session(models.Model):
    movie = models.ForeignKey("movies.Movie", on_delete=models.CASCADE)
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE)
    starts_at = models.DateTimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return f"{self.movie} {self.starts_at:%d.%m.%Y %H:%M}"
