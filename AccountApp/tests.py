from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty


def make_doctor(username="doc1", license_number="123456", phone="22111111"):
    doctor = Doctor.objects.create_user(
        username=username,
        password="pass1234",
        license_number=license_number,
        phone=phone,
    )
    doctor.specialties.add(
        Specialty.objects.get_or_create(
            name="Cardio",
            defaults={"description": "heart"},
        )[0]
    )
    return doctor


def make_patient(username="pat1", national_id="12345678", phone="55111111"):
    return Patient.objects.create_user(
        username=username,
        password="pass1234",
        national_id=national_id,
        phone=phone,
        birth_date=timezone.localdate() - timedelta(days=9000),
    )


def make_appointment(
    patient,
    doctor,
    days=5,
    status=Appointment.Status.PENDING,
    reason="controle",
):
    when = (timezone.now() + timedelta(days=days)).replace(second=0, microsecond=0)
    return Appointment.objects.create(
        patient=patient,
        doctor=doctor,
        reason=reason,
        status=status,
        appointment_date=when,
    )


class DoctorPagesTests(TestCase):
    def test_list_and_detail(self):
        doctor = make_doctor()
        make_appointment(make_patient(), doctor, reason="mal de tete")
        response = self.client.get(reverse("listDoctors"))
        self.assertContains(response, "123456")
        response = self.client.get(reverse("detailDoctor", args=[doctor.pk]))
        self.assertContains(response, "Cardio")
        self.assertContains(response, "mal de tete")

    def test_detail_unknown_doctor_is_404(self):
        self.assertEqual(self.client.get(reverse("detailDoctor", args=[999])).status_code, 404)


class PatientPagesTests(TestCase):
    def setUp(self):
        self.doctor = make_doctor()
        self.patient = make_patient()
        self.other = make_patient("pat2", "87654321", "55222222")

    def test_patient_list_links_to_appointments(self):
        response = self.client.get(reverse("listepatients"))
        self.assertContains(response, "12345678")
        self.assertContains(response, reverse("listeRendezVousByPatient", args=[self.patient.pk]))

    def test_appointments_are_filtered_by_patient(self):
        make_appointment(self.patient, self.doctor, reason="mine")
        make_appointment(self.other, self.doctor, days=6, reason="not mine")
        response = self.client.get(reverse("listeRendezVousByPatient", args=[self.patient.pk]))
        self.assertContains(response, "mine")
        self.assertNotContains(response, "not mine")

    def test_unknown_patient_is_404(self):
        self.assertEqual(self.client.get(reverse("listeRendezVousByPatient", args=[999])).status_code, 404)

    def test_update_link_only_for_pending(self):
        pending = make_appointment(self.patient, self.doctor, days=5)
        confirmed = make_appointment(
            self.patient,
            self.doctor,
            days=6,
            status=Appointment.Status.CONFIRMED,
        )
        response = self.client.get(reverse("listeRendezVousByPatient", args=[self.patient.pk]))
        self.assertContains(response, reverse("updateRDVByPatient", args=[pending.pk]))
        self.assertNotContains(response, reverse("updateRDVByPatient", args=[confirmed.pk]))
        self.assertContains(response, reverse("deleteRDVByPatient", args=[confirmed.pk]))


class UpdateAppointmentTests(TestCase):
    def setUp(self):
        self.doctor = make_doctor()
        self.patient = make_patient()
        self.rdv = make_appointment(self.patient, self.doctor)
        self.url = reverse("updateRDVByPatient", args=[self.rdv.pk])
        self.back = reverse("listeRendezVousByPatient", args=[self.patient.pk])

    def post(self, when, reason="nouveau motif"):
        return self.client.post(
            self.url,
            {
                "appointment_date": when.strftime("%Y-%m-%dT%H:%M"),
                "reason": reason,
            },
        )

    def test_get_form_is_prefilled_with_datetime_local_value(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'type="datetime-local"')
        self.assertContains(response, "controle")

    def test_valid_update_redirects_to_patient_list(self):
        when = timezone.localtime(timezone.now() + timedelta(days=10))
        response = self.post(when)
        self.assertRedirects(response, self.back)
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.reason, "nouveau motif")
        self.assertEqual(self.rdv.status, Appointment.Status.PENDING)
        self.assertEqual(self.rdv.doctor, self.doctor)

    def test_cannot_move_to_the_past(self):
        response = self.post(timezone.localtime(timezone.now() - timedelta(days=1)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "cannot be in the past")

    def test_cannot_clash_with_another_appointment_of_the_doctor(self):
        other = make_appointment(self.patient, self.doctor, days=8)
        response = self.post(timezone.localtime(other.appointment_date))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already has an appointment")

    def test_can_edit_reason_of_appointment_already_in_the_past(self):
        past = make_appointment(self.patient, self.doctor, days=-3)
        response = self.client.post(
            reverse("updateRDVByPatient", args=[past.pk]),
            {
                "appointment_date": timezone.localtime(past.appointment_date).strftime(
                    "%Y-%m-%dT%H:%M"
                ),
                "reason": "corrige",
            },
        )
        self.assertRedirects(response, self.back)
        past.refresh_from_db()
        self.assertEqual(past.reason, "corrige")

    def test_non_pending_cannot_be_updated(self):
        self.rdv.status = Appointment.Status.CONFIRMED
        self.rdv.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.post(timezone.now() + timedelta(days=10)).status_code, 404)


class DeleteAppointmentTests(TestCase):
    def test_confirmation_page_then_delete(self):
        patient, doctor = make_patient(), make_doctor()
        rdv = make_appointment(patient, doctor)
        url = reverse("deleteRDVByPatient", args=[rdv.pk])
        self.assertContains(self.client.get(url), "OUI")
        self.assertTrue(Appointment.objects.filter(pk=rdv.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("listeRendezVousByPatient", args=[patient.pk]))
        self.assertFalse(Appointment.objects.filter(pk=rdv.pk).exists())


class SpecialtyApiTests(TestCase):
    def test_specialities_endpoint_returns_specialties(self):
        Specialty.objects.create(name="Cardiology", description="Heart care")

        response = APIClient().get("/api/specialities/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["name"], "Cardiology")

    def test_specialty_doctors_endpoint_returns_doctors(self):
        doctor = make_doctor()

        response = APIClient().get("/api/specialtydoctors/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["username"], doctor.username)
        self.assertNotIn("password", response.json()[0])
