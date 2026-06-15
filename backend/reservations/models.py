from django.db import models
from django.conf import settings
from rooms.models import Room

User = settings.AUTH_USER_MODEL


class Reservation(models.Model):
    """Modelo para reservas de salas"""

    STATUS_CHOICES = [
        ("pending", "Pendente"),
        ("confirmed", "Confirmada"),
        ("rejected", "Rejeitada"),
        ("cancelled", "Cancelada"),
    ]

    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reservations')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')

    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    purpose = models.CharField(max_length=500)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Controlo de criação e aprovação
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_reservations')
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='approved_reservations')
    rejection_reason = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Para reservas pendentes
    pending_expires_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.room.name} - {self.start_time} ({self.status})"

    @property
    def duration_hours(self):
        delta = self.end_time - self.start_time
        return delta.total_seconds() / 3600

    class Meta:
        verbose_name = "Reservation"
        verbose_name_plural = "Reservations"
        ordering = ['-start_time']
        indexes = [
            models.Index(fields=['room', 'start_time', 'end_time', 'status']),
        ]


class WaitlistEntry(models.Model):
    """Modelo para lista de espera de reservas"""

    reservation = models.ForeignKey(Reservation, on_delete=models.CASCADE, related_name='waitlist_entries')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='waitlist_entries')
    created_at = models.DateTimeField(auto_now_add=True)
    notified_at = models.DateTimeField(null=True, blank=True)
    accepted = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.email} - {self.reservation.room.name}"

    class Meta:
        verbose_name = "Waitlist Entry"
        verbose_name_plural = "Waitlist Entries"
        ordering = ['created_at']


class Notification(models.Model):
    """Modelo para notificações do sistema"""

    NOTIFICATION_TYPES = [
        ('reservation_confirmed', 'Reserva Confirmada'),
        ('reservation_rejected', 'Reserva Rejeitada'),
        ('waitlist_offer', 'Oferta de Lista de Espera'),
        ('reminder', 'Lembrete'),
        ('conflict', 'Conflito Detectado'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.type}"

    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-created_at']