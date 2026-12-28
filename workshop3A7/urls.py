"""
URL configuration for workshop3A7 project.

The `urlpatterns` list routes URLs to views.
"""
from django.contrib import admin
from django.urls import include, path
from rest_framework import routers

from AccountApp.views_api import SpecialtyDoctorViewSet, SpecialtyViewSet

router = routers.DefaultRouter()
router.register('specialities', SpecialtyViewSet, basename='speciality')
router.register('specialties', SpecialtyViewSet, basename='specialty')
router.register('specialtydoctors', SpecialtyDoctorViewSet, basename='specialtydoctor')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('account/', include('AccountApp.urls')),
    path('api/', include(router.urls)),
]
