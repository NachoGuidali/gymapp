from django.contrib import admin
from .models import Reservation

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['user', 'slot', 'status', 'created_at']
    list_filter = ['status', 'tenant']
