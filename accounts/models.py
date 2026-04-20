from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_OWNER = 'owner'
    ROLE_STAFF = 'staff'
    ROLE_CLIENT = 'client'
    ROLE_CHOICES = [
        (ROLE_OWNER, 'Dueño'),
        (ROLE_STAFF, 'Staff'),
        (ROLE_CLIENT, 'Cliente'),
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=ROLE_CLIENT)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    tenant = models.ForeignKey(
        'core.Tenant', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='members'
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

    @property
    def is_owner(self):
        return self.role == self.ROLE_OWNER

    @property
    def is_client(self):
        return self.role == self.ROLE_CLIENT
