from django.db import models


class Payment(models.Model):
    METHOD_CASH = 'cash'
    METHOD_ONLINE = 'online'
    METHOD_TRANSFER = 'transfer'
    METHOD_CHOICES = [
        (METHOD_CASH, 'Efectivo'),
        (METHOD_ONLINE, 'Online (MercadoPago)'),
        (METHOD_TRANSFER, 'Transferencia'),
    ]

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_REFUNDED = 'refunded'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pendiente'),
        (STATUS_APPROVED, 'Aprobado'),
        (STATUS_REJECTED, 'Rechazado'),
        (STATUS_REFUNDED, 'Reembolsado'),
    ]

    TYPE_RESERVATION = 'reservation'
    TYPE_MEMBERSHIP = 'membership'
    TYPE_CHOICES = [
        (TYPE_RESERVATION, 'Reserva'),
        (TYPE_MEMBERSHIP, 'Membresía'),
    ]

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, related_name='payments')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='payments')
    payment_type = models.CharField(max_length=15, choices=TYPE_CHOICES)
    method = models.CharField(max_length=15, choices=METHOD_CHOICES, default=METHOD_CASH)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_PENDING)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reservation = models.OneToOneField(
        'reservations.Reservation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='payment'
    )
    membership = models.ForeignKey(
        'memberships.Membership', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='payments'
    )
    mp_preference_id = models.CharField(max_length=200, blank=True)
    mp_payment_id = models.CharField(max_length=200, blank=True)
    mp_external_reference = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - ${self.amount} - {self.get_status_display()}"
