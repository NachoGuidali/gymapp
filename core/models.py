from django.db import models
from django.utils.text import slugify


class Tenant(models.Model):
    PLAN_BASIC = 'basic'
    PLAN_PRO = 'pro'
    PLAN_CHOICES = [
        (PLAN_BASIC, 'Básico'),
        (PLAN_PRO, 'Pro'),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    primary_color = models.CharField(max_length=7, default='#3B82F6')
    plan = models.CharField(max_length=10, choices=PLAN_CHOICES, default=PLAN_BASIC)
    is_active = models.BooleanField(default=True)
    owner = models.OneToOneField(
        'accounts.User', on_delete=models.PROTECT,
        related_name='owned_tenant', null=True, blank=True
    )
    address = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    plan_expires_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
