from django.db import models
from django.utils import timezone


class Reservation(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_CONFIRMED, 'Confirmada'),
        (STATUS_CANCELLED, 'Cancelada'),
        (STATUS_COMPLETED, 'Completada'),
    ]

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, related_name='reservations')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='reservations')
    slot = models.ForeignKey('activities.TimeSlot', on_delete=models.CASCADE, related_name='reservations')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'slot']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.slot}"

    @property
    def is_cancellable(self):
        return self.status in [self.STATUS_PENDING, self.STATUS_CONFIRMED]
