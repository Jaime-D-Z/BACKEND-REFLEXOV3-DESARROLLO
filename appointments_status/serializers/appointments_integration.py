from rest_framework import serializers
from ..models import AppointmentIntegration

class AppointmentIntegrationSerializer(serializers.ModelSerializer):
    """
    Serializer para el modelo AppointmentIntegration.
    Maneja la integración de citas con sistemas externos (ej. GoHighLevel).
    """

    # Campos de relación
    appointment_details = serializers.CharField(
        source='appointment.__str__',
        read_only=True
    )

    class Meta:
        model = AppointmentIntegration
        fields = [
            'id',
            'appointment',
            'appointment_details',
            'ghl_id',
            'calendar_id',
            'contact_id',
            'location_id',
            'assigned_user_id',
            'title',  # NUEVO
            'appointment_status',  # NUEVO
            'start_time',
            'end_time',
            'notes',
            'source',
            'date_added',
            'date_updated',
        ]
        read_only_fields = ['id', 'date_added', 'date_updated']

    def validate_ghl_id(self, value):
        """Validación personalizada para el ID de GHL"""
        if not value.strip():
            raise serializers.ValidationError(
                "El ID de GHL no puede estar vacío."
            )
        return value.strip()

    def validate(self, data):
        """Validación a nivel de objeto"""
        start_time = data.get('start_time')
        end_time = data.get('end_time')

        if start_time and end_time and start_time >= end_time:
            raise serializers.ValidationError(
                "La fecha de inicio debe ser anterior a la fecha de fin."
            )

        return data
