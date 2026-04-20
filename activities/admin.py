from django.contrib import admin
from .models import Activity, Schedule, TimeSlot

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['name', 'tenant', 'activity_type', 'capacity', 'price', 'is_active']
    list_filter = ['activity_type', 'is_active', 'tenant']

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['activity', 'get_day_of_week_display', 'start_time', 'end_time']

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['activity', 'date', 'start_time', 'end_time', 'capacity', 'available_spots']
    list_filter = ['activity__tenant', 'date']
