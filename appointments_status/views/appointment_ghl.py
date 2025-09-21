from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
from requests.exceptions import HTTPError
from ..models import Appointment, AppointmentIntegration
from ..serializers import AppointmentIntegrationSerializer
from ..services.ghl_service import GHLService, get_default_location_id

ghl_service = GHLService()


class AppointmentWebhookView(APIView):
    """
    Endpoint para recibir webhooks desde GoHighLevel
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        try:
            ghl_service.process_webhook(request.data)
            return Response({"message": "Webhook procesado"}, status=200)
        except Exception as e:
            return Response({"error": str(e)}, status=500)

    def get(self, request, *args, **kwargs):
        return Response({"message": "Webhook endpoint activo"}, status=200)


class AppointmentCreateView(APIView):
    """
    Endpoint para crear, actualizar y cancelar citas
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, *args, **kwargs):
        data = request.data or {}
        required_fields = ["patient_id", "therapist_id", "appointment_date", "appointment_type"]
        for f in required_fields:
            if f not in data:
                return Response({"error": f"Falta el campo: {f}"}, status=400)

        try:
            # Crear cita local
            appointment = Appointment.objects.create(
                patient_id=data["patient_id"],
                therapist_id=data["therapist_id"],
                appointment_date=data["appointment_date"],
                appointment_type=data.get("appointment_type"),
                room=data.get("room"),
                appointment_status="PENDIENTE",
                payment=data.get("payment", 0.00),
                ticket_number=data.get("ticket_number"),
                created_at=timezone.now(),
                updated_at=timezone.now(),
            )

            # Payload para GHL
            ghl_payload = {
                "calendarId": data.get("calendarId"),
                "contactId": data.get("contactId"),
                "startTime": data.get("startTime"),
                "endTime": data.get("endTime"),
                "title": data.get("title", "Cita clínica"),
                "notes": data.get("notes", ""),
                "locationId": data.get("locationId", get_default_location_id()),
            }

            try:
                ghl_data = ghl_service.create_appointment(ghl_payload)
            except HTTPError as e:
                error_json = e.response.json() if e.response else {"message": str(e)}
                appointment.delete()
                return Response({
                    "error": "No se pudo crear la cita en GHL",
                    "details": error_json
                }, status=e.response.status_code if e.response else 400)

            # Guardar integración local
            integration, _ = AppointmentIntegration.objects.update_or_create(
                appointment_id=appointment.id,
                defaults={
                    "ghl_id": ghl_data.get("id"),
                    "location_id": ghl_data.get("locationId"),
                    "calendar_id": ghl_data.get("calendarId"),
                    "contact_id": ghl_data.get("contactId"),
                    "title": ghl_data.get("title"),
                    "appointment_status": ghl_data.get("appointmentStatus"),
                    "assigned_user_id": ghl_data.get("assignedUserId"),
                    "notes": ghl_data.get("notes"),
                    "start_time": ghl_service._to_datetime(ghl_data.get("startTime")),
                    "end_time": ghl_service._to_datetime(ghl_data.get("endTime")),
                    "source": ghl_data.get("source"),
                }
            )

            result = AppointmentIntegrationSerializer(integration).data
            result["appointment_local_id"] = appointment.id
            return Response(result, status=201)

        except Exception as e:
            return Response({"error": str(e)}, status=500)

    def put(self, request, *args, **kwargs):
        try:
            appointment_id = request.data.get("appointment_id")
            if not appointment_id:
                return Response({"error": "Falta appointment_id"}, status=400)

            appointment = Appointment.objects.get(id=appointment_id)
            for field in [
                "patient_id", "therapist_id", "appointment_date",
                "appointment_type", "room", "payment", "ticket_number"
            ]:
                if field in request.data:
                    setattr(appointment, field, request.data[field])
            appointment.updated_at = timezone.now()
            appointment.save()

            integration = AppointmentIntegration.objects.filter(appointment_id=appointment.id).first()
            if integration and integration.ghl_id:
                ghl_payload = {
                    "calendarId": request.data.get("calendarId", integration.calendar_id),
                    "contactId": request.data.get("contactId", integration.contact_id),
                    "startTime": request.data.get(
                        "startTime",
                        integration.start_time.isoformat() if integration.start_time else None
                    ),
                    "endTime": request.data.get(
                        "endTime",
                        integration.end_time.isoformat() if integration.end_time else None
                    ),
                    "title": request.data.get("title", integration.title),
                    "notes": request.data.get("notes", integration.notes),
                    "locationId": integration.location_id or get_default_location_id(),
                }
                ghl_data = ghl_service.update_appointment(integration.ghl_id, ghl_payload)

                integration.title = ghl_data.get("title", integration.title)
                integration.notes = ghl_data.get("notes", integration.notes)
                integration.start_time = ghl_service._to_datetime(
                    ghl_data.get("startTime", integration.start_time)
                )
                integration.end_time = ghl_service._to_datetime(
                    ghl_data.get("endTime", integration.end_time)
                )
                integration.date_updated = timezone.now()
                integration.save()

            return Response({"message": "Cita actualizada correctamente"}, status=200)

        except Appointment.DoesNotExist:
            return Response({"error": "La cita no existe"}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=500)

    def patch(self, request, *args, **kwargs):
        try:
            appointment_id = request.data.get("appointment_id")
            if not appointment_id:
                return Response({"error": "Falta appointment_id"}, status=400)

            appointment = Appointment.objects.get(id=appointment_id)
            appointment.appointment_status = "CANCELADO"
            appointment.updated_at = timezone.now()
            appointment.save(update_fields=["appointment_status", "updated_at"])

            integration = AppointmentIntegration.objects.filter(appointment_id=appointment.id).first()
            if integration and integration.ghl_id:
                ghl_service.cancel_appointment(integration.ghl_id, integration.location_id or get_default_location_id())
                integration.appointment_status = "cancelled"
                integration.date_updated = timezone.now()
                integration.save(update_fields=["appointment_status", "date_updated"])

            return Response({"message": "Cita cancelada correctamente"}, status=200)

        except Appointment.DoesNotExist:
            return Response({"error": "La cita no existe"}, status=404)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
