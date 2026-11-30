from django.shortcuts import render
from django.http import Http404, HttpResponse
from django.views.generic import CreateView, ListView
from .models import *
from django.urls import reverse_lazy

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
