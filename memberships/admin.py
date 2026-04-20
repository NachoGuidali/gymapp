from django.contrib import admin
from .models import MembershipPlan, Membership, Attendance

@admin.register(MembershipPlan)
class MembershipPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'tenant', 'price', 'sessions_per_week', 'is_active']

@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'tenant']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['membership', 'checked_in_at']
