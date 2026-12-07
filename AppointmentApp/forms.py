from django import forms

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    """Form used by a patient to edit one of his appointments.

    Only the date and the reason can be changed; doctor, patient and status
    stay untouched.
    """

    class Meta:
        model = Appointment
        fields = ['appointment_date', 'reason']
        labels = {
            'appointment_date': 'Date du rdv',
            'reason': 'Raison/Motif',
        }
        widgets = {
            # The .rar model uses a DateTimeField (the zip used a DateField),
            # so the browser widget must be a date *and time* picker.
            'appointment_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'reason': forms.Textarea(attrs={'rows': 3}),
        }
