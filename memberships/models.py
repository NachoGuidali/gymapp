from django.db import models
from django.utils import timezone


class MembershipPlan(models.Model):
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, related_name='membership_plans')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    sessions_per_week = models.PositiveIntegerField(null=True, blank=True, help_text='Nulo = ilimitado')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.tenant} - {self.name}"


class Membership(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_EXPIRED = 'expired'
    STATUS_SUSPENDED = 'suspended'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Activa'),
        (STATUS_EXPIRED, 'Vencida'),
        (STATUS_SUSPENDED, 'Suspendida'),
    ]

    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, related_name='memberships')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='memberships')
    plan = models.ForeignKey(MembershipPlan, on_delete=models.PROTECT, related_name='memberships')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.user.email} - {self.plan.name}"

    @property
    def is_active(self):
        today = timezone.now().date()
        return self.status == self.STATUS_ACTIVE and self.start_date <= today <= self.end_date

    def save(self, *args, **kwargs):
        today = timezone.now().date()
        if self.end_date < today and self.status == self.STATUS_ACTIVE:
            self.status = self.STATUS_EXPIRED
        super().save(*args, **kwargs)


class Attendance(models.Model):
    membership = models.ForeignKey(Membership, on_delete=models.CASCADE, related_name='attendances')
    reservation = models.OneToOneField(
        'reservations.Reservation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='attendance'
    )
    checked_in_at = models.DateTimeField(default=timezone.now)
    checked_in_by = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL, null=True, blank=True
    )

    def __str__(self):
        return f"{self.membership.user.email} - {self.checked_in_at.date()}"
