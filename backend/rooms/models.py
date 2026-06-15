from django.db import models


class Building(models.Model):
    """Modelo para edifícios da universidade"""

    name = models.CharField(max_length=100, unique=True)
    address = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Building"
        verbose_name_plural = "Buildings"
        ordering = ['name']


class Equipment(models.Model):
    """Modelo para equipamentos disponíveis nas salas"""

    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=10, blank=True)  # Para emoji ou ícone
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Equipment"
        verbose_name_plural = "Equipment"
        ordering = ['name']


class Room(models.Model):
    """Modelo para salas"""

    ROOM_TYPES = [
        ('aula', 'Sala de Aula'),
        ('laboratorio', 'Laboratório'),
        ('reuniao', 'Sala de Reuniões'),
        ('auditorio', 'Auditório'),
    ]

    name = models.CharField(max_length=100)
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='rooms')
    capacity = models.PositiveIntegerField()
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES, default='aula')
    equipment = models.ManyToManyField(Equipment, blank=True, related_name='rooms')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.building.name})"

    class Meta:
        verbose_name = "Room"
        verbose_name_plural = "Rooms"
        ordering = ['building__name', 'name']
        unique_together = ['name', 'building']  # Nomes únicos por edifício