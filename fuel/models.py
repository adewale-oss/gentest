from django.db import models

from equipment.models import Generator


class FuelReading(models.Model):
    generator = models.ForeignKey(
        Generator, on_delete=models.CASCADE, related_name="readings"
    )
    recorded_at = models.DateTimeField()
    level_litres = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        ordering = ["recorded_at"]
