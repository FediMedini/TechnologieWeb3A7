from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty, User


class AppointmentInline(admin.TabularInline):
    model = Appointment
    extra = 0


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = (
        "username",
        "first_name",
        "last_name",
        "email",
        "is_staff",
        "is_active",
    )
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("username", "first_name", "last_name", "email")
    ordering = ("username",)
    list_per_page = 25
    readonly_fields = ("last_login", "date_joined")
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Personal information", {"fields": ("email", "first_name", "last_name")}),
    )


@admin.register(Doctor)
class DoctorAdmin(DjangoUserAdmin):
    inlines = (AppointmentInline,)
    list_display = (
        "username",
        "first_name",
        "last_name",
        "email",
        "license_number",
        "phone",
        "is_active",
    )
    list_filter = ("is_active", "specialties")
    search_fields = (
        "username",
        "first_name",
        "last_name",
        "email",
        "license_number",
        "phone",
        "specialties__name",
    )
    ordering = ("last_name", "first_name")
    list_per_page = 25
    readonly_fields = ("last_login", "date_joined", "created_at", "updated_at")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Professional information", {"fields": ("license_number", "phone", "specialties")}),
        ("Record dates", {"fields": ("created_at", "updated_at")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "Personal information",
            {"fields": ("email", "first_name", "last_name")},
        ),
        (
            "Professional information",
            {"fields": ("license_number", "phone", "specialties")},
        ),
    )


@admin.register(Patient)
class PatientAdmin(DjangoUserAdmin):
    list_display = (
        "username",
        "first_name",
        "last_name",
        "email",
        "national_id",
        "phone",
        "birth_date",
        "is_active",
    )
    list_filter = ("is_active", "birth_date")
    search_fields = (
        "username",
        "first_name",
        "last_name",
        "email",
        "national_id",
        "phone",
    )
    ordering = ("last_name", "first_name")
    list_per_page = 25
    readonly_fields = ("last_login", "date_joined", "created_at", "updated_at")
    fieldsets = DjangoUserAdmin.fieldsets + (
        ("Patient information", {"fields": ("national_id", "phone", "birth_date")}),
        ("Record dates", {"fields": ("created_at", "updated_at")}),
    )
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "Personal information",
            {"fields": ("email", "first_name", "last_name")},
        ),
        ("Patient information", {"fields": ("national_id", "phone", "birth_date")}),
    )


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name", "description", "created_at", "updated_at")
    search_fields = ("name", "description")
    ordering = ("name",)
    list_per_page = 25
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Specialty", {"fields": ("name", "description")}),
        ("Record dates", {"fields": ("created_at", "updated_at")}),
    )


admin.site.site_header = "Medical Practice Administration"
admin.site.site_title = "Medical Practice Admin"
admin.site.index_title = "Manage the medical practice"
