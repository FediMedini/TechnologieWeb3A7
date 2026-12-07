from django.shortcuts import render, get_object_or_404
from django.http import Http404, HttpResponse
from django.views.generic import CreateView, ListView, UpdateView, DeleteView
from .models import *
from django.urls import reverse_lazy, reverse
from AppointmentApp.models import Appointment
from AppointmentApp.forms import AppointmentForm

# Create your views here.
def home(request, name):
    return HttpResponse(f"Hello {name}")
class AddDoctorView(CreateView):
    model = Doctor
    fields = '__all__'
    template_name = 'account/form.html'
    success_url = reverse_lazy('listDoctors')  # Redirect to the list of doctors after successful creation
def detailDoctor(request, id):
    try:
        doctor = Doctor.objects.get(pk=id)
    except Doctor.DoesNotExist:
        raise Http404("Doctor not found")
    list_app = doctor.appointments.all()
    return render(request, 'account/detail_doctor.html', {'doc': doctor, 'liste': list_app})

class ListDoctorsView(ListView):
    model = Doctor
    template_name = 'account/liste.html'
    context_object_name = 'doctors'


# ---------------------------------------------------------------------------
# Patients and their appointments (ported from the zip: ListPatient, MesRdvs,
# UpdateRdvView, DeleteAppointement -> renamed to match this project's naming)
# ---------------------------------------------------------------------------
class ListPatientsView(ListView):
    """List all patients, each with a link to his appointments."""
    model = Patient
    template_name = 'account/liste_patient.html'
    context_object_name = 'patients'


class PatientAppointmentsView(ListView):
    """List the appointments of one patient (404 if the patient does not exist)."""
    context_object_name = 'listerendezvous'
    template_name = 'account/RendezVousbyPatient.html'

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs['user_id'])
        # select_related('doctor') avoids one extra query per row in the template
        return Appointment.objects.filter(patient=self.patient).select_related('doctor')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context


class UpdateAppointmentView(UpdateView):
    """Edit the date/reason of an appointment.

    Only PENDING appointments can be edited. The list page already hides the
    link for the others, but the view enforces it too (404), otherwise anyone
    could still open the URL by hand.
    """
    form_class = AppointmentForm
    template_name = 'account/rdv_patient_form.html'

    def get_queryset(self):
        return Appointment.objects.filter(status=Appointment.Status.PENDING)

    def get_success_url(self):
        return reverse('listeRendezVousByPatient', args=[self.object.patient_id])


class DeleteAppointmentView(DeleteView):
    """Ask for confirmation, then delete an appointment."""
    model = Appointment
    template_name = 'account/confirm_rdv.html'

    def get_success_url(self):
        return reverse('listeRendezVousByPatient', args=[self.object.patient_id])
