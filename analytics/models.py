from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
# Create your models here.
from django.contrib.auth import get_user_model
User = get_user_model()

class DailyStat(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    inbox_count = models.IntegerField(default=0)
    sent_count = models.IntegerField(default=0)
    work = models.IntegerField(default=0)
    personal = models.IntegerField(default=0)
    promotions = models.IntegerField(default=0)

    class Meta:
        unique_together = ("owner","date")
        indexes = [models.Index(fields=["owner","date"])]

class HourlyActivity(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    hour = models.IntegerField(
          validators=[MinValueValidator(0), MaxValueValidator(23)]
      )
    received = models.IntegerField(default=0)
    sent = models.IntegerField(default=0)

    class Meta:
        unique_together = ("owner", "date","hour")
        indexes = [models.Index(fields=["owner","date", "hour"]),
                   models.Index(fields=["owner","date"])
                   ]
        order= ["date", "hour"]

    def __str__(self):
        return f"{self.owner.username} - {self.date} {self.hour:02d}:00 (R:{self.received}, S:{self.sent})"
