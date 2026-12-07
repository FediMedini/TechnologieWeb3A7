from django.urls import path
from .views import (
    AddDoctorView, detailDoctor, home, ListDoctorsView,
    ListPatientsView, PatientAppointmentsView,
    UpdateAppointmentView, DeleteAppointmentView,
)
urlpatterns = [   
    path('home/<str:name>/', home, name='homePage'),   
    path('doctors/', ListDoctorsView.as_view(), name='listDoctors'),
    path('doctors/<int:id>/', detailDoctor, name='detailDoctor'),
    path('doctors/create/', AddDoctorView.as_view(), name='createDoctor'),
    path('add_doctor/', AddDoctorView.as_view(), name='add_doctor'),

    # --- patients and their appointments (new) ---
    path('patients/', ListPatientsView.as_view(), name='listepatients'),
    path('patients/<int:user_id>/rendezvous/', PatientAppointmentsView.as_view(), name='listeRendezVousByPatient'),
    # <int:pk> below is the *appointment* id, not the patient id
    path('patients/<int:pk>/rendezvous/update/', UpdateAppointmentView.as_view(), name='updateRDVByPatient'),
    path('patients/<int:pk>/rendezvous/delete/', DeleteAppointmentView.as_view(), name='deleteRDVByPatient'),
]
