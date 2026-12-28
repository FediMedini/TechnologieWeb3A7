from rest_framework import viewsets

from .models import Doctor, Specialty
from .serializers import SpecialtyDoctorSerializer, SpecialtySerializer


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer


class SpecialtyDoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = SpecialtyDoctorSerializer
