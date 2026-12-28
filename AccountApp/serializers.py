from rest_framework import serializers

from .models import Doctor, Specialty


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class SpecialtyDoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'license_number',
            'phone',
            'specialties',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
