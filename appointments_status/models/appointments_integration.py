from django.db import models

class AppointmentIntegration(models.Model):
    """
    Modelo para integrar las citas con sistemas externos (ej. GoHighLevel).
    Guarda solo los datos de integración, no la lógica médica.
    """
    appointment = models.OneToOneField(
        'appointments_status.Appointment',
        on_delete=models.CASCADE,
        related_name="ghl_integration",
        verbose_name="Cita"
    )

    # IDs externos en GHL
    ghl_id = models.CharField(max_length=255, unique=True, db_index=True)
    calendar_id = models.CharField(max_length=255, blank=True, null=True)
    contact_id = models.CharField(max_length=255, blank=True, null=True)
    location_id = models.CharField(max_length=255, blank=True, null=True)
    assigned_user_id = models.CharField(max_length=255, blank=True, null=True)

    # NUEVOS CAMPOS
    title = models.CharField(max_length=255, blank=True, null=True)
    appointment_status = models.CharField(max_length=20, blank=True, null=True)

    # Fechas de sincronización
    start_time = models.DateTimeField(blank=True, null=True)
    end_time = models.DateTimeField(blank=True, null=True)

    # Info adicional
    notes = models.TextField(blank=True, null=True)
    source = models.CharField(max_length=100, blank=True, null=True)

    # Auditoría de sincronización
    date_added = models.DateTimeField(auto_now_add=True)
    date_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments_integration"
        verbose_name = "Integración de Cita"
        verbose_name_plural = "Integraciones de Citas"

    def __str__(self):
        return f"Integración {self.ghl_id} - {self.appointment}"
