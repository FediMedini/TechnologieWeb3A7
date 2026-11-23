from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.core.validators import RegexValidator   

# Create your models here.
def validate_birth_date(value):
    if value > timezone.localdate():
        raise ValidationError("Birth date cannot be in the future.")
class User (AbstractUser):
    pass

class Doctor (User):
    license_number = models.CharField(max_length=6, unique=True , validators=[MinLengthValidator(6)])
    phone = models.CharField(max_length=8, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    specialties = models.ManyToManyField("AccountApp.Specialty", related_name='doctors')
    class Meta:
            verbose_name = "Doctor"
            verbose_name_plural = "Doctors"

class Patient(User):
    national_id = models.CharField(
        max_length=9,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\d{8}$',  # à adapter à ton énoncé
                message="L'identifiant national doit contenir 8 chiffres."
            )
        ]
    )
    phone = models.CharField(max_length=8, unique=True)
    birth_date = models.DateField(validators=[validate_birth_date])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
            verbose_name = "Patient"
            verbose_name_plural = "Patients"

class Specialty(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Specialty"
        verbose_name_plural = "Specialties"


    def __str__(self):
        return self.name