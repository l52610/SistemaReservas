from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    """Modelo para definir papéis/perfis de utilizador"""

    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    # Permissões associadas ao role
    can_make_reservations = models.BooleanField(default=True)
    has_priority = models.BooleanField(default=False)
    can_approve_reservations = models.BooleanField(default=False)
    can_import_data = models.BooleanField(default=False)
    can_manage_rooms = models.BooleanField(default=False)
    can_manage_equipment = models.BooleanField(default=False)
    can_manage_buildings = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    lose_waitlist_priority = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Role"
        verbose_name_plural = "Roles"


class User(AbstractUser):
    """Modelo de utilizador personalizado"""

    email = models.EmailField(unique=True)
    role = models.ForeignKey(Role, on_delete=models.PROTECT, null=True, blank=True)

    # Permissões específicas por edifício (para secretariado)
    building_access = models.ManyToManyField('rooms.Building', blank=True, related_name='users_with_access')

    # Override para perda de prioridade na lista de espera
    lose_waitlist_priority_override = models.BooleanField(null=True, blank=True)

    # Campos para controlo
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def has_waitlist_priority(self):
        """Determina se o utilizador perde prioridade na waitlist"""
        if self.lose_waitlist_priority_override is not None:
            return not self.lose_waitlist_priority_override
        return not (self.role and self.role.lose_waitlist_priority)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
