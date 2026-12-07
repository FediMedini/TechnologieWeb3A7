# myproject-3A7

Django 5.2 medical-appointments project (`AccountApp` + `AppointmentApp`).

## Run

```bash
uv sync            # or: pip install "django==5.2.*"
python manage.py migrate
python manage.py runserver
python manage.py test
```

## Pages (all under `/account/`)

| URL | Name | What it does |
|---|---|---|
| `doctors/` | `listDoctors` | list doctors |
| `doctors/<id>/` | `detailDoctor` | doctor details, specialties and appointments |
| `doctors/create/` | `createDoctor` | add a doctor |
| `patients/` | `listepatients` | list patients |
| `patients/<patient_id>/rendezvous/` | `listeRendezVousByPatient` | appointments of one patient |
| `patients/<appointment_id>/rendezvous/update/` | `updateRDVByPatient` | edit date/reason (PENDING appointments only) |
| `patients/<appointment_id>/rendezvous/delete/` | `deleteRDVByPatient` | confirm, then delete an appointment |
