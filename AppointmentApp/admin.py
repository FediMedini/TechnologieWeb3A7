from django.contrib import admin
from .models import Appointment
from AccountApp.models import Doctor


# Register your models here.

@admin.action(description='Confirm selected appointments')
def confirm_appointment(modeladmin, request, queryset):
    queryset.update(status='confirmed')
@admin.register(Appointment)
class AppointmentAdminPers(admin.ModelAdmin):
    actions = [confirm_appointment]
    list_display = ('status', 'appointment_date')
    list_filter = ('status', 'appointment_date')
    list_editable = ('appointment_date',)
    search_fields = ('status', 'reason')
    list_per_page = 2
    ordering = ('-appointment_date',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('description',{
            'fields':('reason','status')}),
        ('date + duration',{
            'fields':('appointment_date', 'duration_minutes')}),
        ('patient/doctor',{
            'fields':('patient', 'doctor')}),
        ('panification',{
            'fields':('created_at', 'updated_at')}
        )
    )
#admin.site.register(Appointment,AppointmentAdminPers)