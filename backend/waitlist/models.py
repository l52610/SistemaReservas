from django.db import models
from django.conf import settings
from reservations.models import Reservation


User = settings.AUTH_USER_MODEL


class WaitlistEntry(models.Model):

    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE)

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    notified = models.BooleanField(default=False)

    accepted = models.BooleanField(default=False)