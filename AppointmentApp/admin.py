from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from .models import Appointment


class DateAppointmentFilter(admin.SimpleListFilter):
    title = "appointment date"
    parameter_name = "appointment_period"

    def lookups(self, request, model_admin):
        return (
            ("today", "Today"),
            ("upcoming", "Upcoming"),
            ("week", "This week"),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == "today":
            return queryset.filter(appointment_date__date=today)
        if self.value() == "upcoming":
            return queryset.filter(appointment_date__date__gt=today)
        if self.value() == "week":
            start = today - timedelta(days=today.weekday())
            end = start + timedelta(days=6)
            return queryset.filter(appointment_date__date__range=(start, end))
        return queryset


@admin.action(description="Confirm selected appointments")
def confirm_appointment(modeladmin, request, queryset):
    queryset.update(status=Appointment.Status.CONFIRMED)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    actions = (confirm_appointment,)
    list_display = (
        "doctor",
        "patient",
        "appointment_date",
        "status",
        "duration_minutes",
    )
    list_filter = ("status", DateAppointmentFilter)
    list_editable = ("appointment_date",)
    search_fields = (
        "reason",
        "doctor__username",
        "doctor__first_name",
        "doctor__last_name",
        "patient__username",
        "patient__first_name",
        "patient__last_name",
    )
    list_select_related = ("doctor", "patient")
    list_per_page = 25
    ordering = ("-appointment_date",)
    date_hierarchy = "appointment_date"
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Appointment", {"fields": ("reason", "status", "prescription")}),
        ("Date and duration", {"fields": ("appointment_date", "duration_minutes")}),
        ("Patient and doctor", {"fields": ("patient", "doctor")}),
        ("Record dates", {"fields": ("created_at", "updated_at")}),
    )
