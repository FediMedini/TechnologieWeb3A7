from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from AccountApp.models import Patient, Doctor

# Create your models here.

class Appointment(models.Model):
    reason = models.TextField()
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateTimeField()
    prescription = models.FileField(upload_to='prescriptions/', blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'

    status = models.CharField(              # same indentation as `class Status`
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    def clean(self):
        super().clean()
        # The "not in the past" rule only applies to a new appointment or when
        # the date is being changed. Otherwise a patient could not edit the
        # reason of an appointment whose date is already behind us.
        # (Ported from the zip, whose check was inverted: it ran on unchanged dates.)
        date_changed = self._state.adding or not Appointment.objects.filter(
            pk=self.pk,
            appointment_date=self.appointment_date,
        ).exists()
        if date_changed and self.appointment_date and self.appointment_date <= timezone.now():
            raise ValidationError("Appointment date cannot be in the past.")

        if self.doctor_id and self.appointment_date and Appointment.objects.filter(
            doctor_id=self.doctor_id,
            appointment_date=self.appointment_date,
        ).exclude(pk=self.pk).exists():
            raise ValidationError(
                "This doctor already has an appointment at this date and time."
            )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_appointment_per_doctor',
                violation_error_message=(
                    'This doctor already has an appointment at this date and time.'
                ),
            )
        ]
        ordering = ['-appointment_date']

    def __str__(self):
        # Readable label for the admin and for the delete-confirmation page.
        return f"RDV #{self.pk} - {self.reason[:40]}"
