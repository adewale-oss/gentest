from django.db import models


class Site(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Generator(models.Model):
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="generators")
    name = models.CharField(max_length=100)
    tank_capacity_litres = models.DecimalField(max_digits=8, decimal_places=2)
    low_fuel_threshold_pct = models.PositiveIntegerField(default=20)

    def __str__(self):
        return f"{self.site.name} - {self.name}"
