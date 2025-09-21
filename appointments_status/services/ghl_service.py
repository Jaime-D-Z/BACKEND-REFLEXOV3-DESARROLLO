import os
import requests
from django.conf import settings
from django.utils.dateparse import parse_datetime
from django.utils import timezone
from dotenv import load_dotenv
from ..models import AppointmentIntegration

# Cargar .env
load_dotenv()

GHL_BASE_URL = "https://services.leadconnectorhq.com"
GHL_API_VERSION = os.getenv("GHL_API_VERSION", "2021-04-15")
ACCESS_TOKEN = os.getenv("GHL_ACCESS_TOKEN")
GHL_LOCATION_ID = os.getenv("GHL_LOCATION_ID")

# Validar variables críticas
if not ACCESS_TOKEN:
    raise Exception("Falta configurar GHL_ACCESS_TOKEN en .env")
if not GHL_LOCATION_ID:
    raise Exception("Falta configurar GHL_LOCATION_ID en .env")

print(f"🔹 GHL_LOCATION_ID cargado: {GHL_LOCATION_ID}")  # Debug

def get_default_location_id():
    """Función para usar la location ID en cualquier archivo."""
    return GHL_LOCATION_ID

class GHLService:
    """Servicio para manejar integración con GoHighLevel (GHL)."""

    @staticmethod
    def _to_datetime(iso_str):
        if not iso_str:
            return None
        dt = parse_datetime(iso_str)
        if dt and settings.USE_TZ and timezone.is_naive(dt):
            dt = timezone.make_aware(dt, timezone.get_current_timezone())
        return dt

    @staticmethod
    def _build_headers(location_id=None):
        final_location_id = location_id or GHL_LOCATION_ID
        print(f"🔹 _build_headers -> LocationId usado: {final_location_id}")
        return {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Version": GHL_API_VERSION,
            "Content-Type": "application/json",
            "LocationId": final_location_id,
        }

    def create_appointment(self, payload):
        url = f"{GHL_BASE_URL}/calendars/events/appointments"
        headers = self._build_headers(payload.get("locationId"))

        print("=== GHL Create Appointment ===")
        print("URL:", url)
        print("Headers:", headers)
        print("Payload:", payload)
        print("===============================")

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=15)
            resp.raise_for_status()
            print("✅ Respuesta GHL:", resp.json())
            return resp.json()
        except requests.exceptions.HTTPError as e:
            print("❌ Error GHL:", e.response.status_code, e.response.text)
            raise

    def update_appointment(self, ghl_id, payload, location_id=None):
        url = f"{GHL_BASE_URL}/calendars/events/appointments/{ghl_id}"
        headers = self._build_headers(location_id)

        print("=== GHL Update Appointment ===")
        print("URL:", url)
        print("Headers:", headers)
        print("Payload:", payload)
        print("===============================")

        try:
            resp = requests.put(url, headers=headers, json=payload, timeout=15)
            resp.raise_for_status()
            print("✅ Respuesta GHL:", resp.json())
            return resp.json()
        except requests.exceptions.HTTPError as e:
            print("❌ Error GHL:", e.response.status_code, e.response.text)
            raise

    def cancel_appointment(self, ghl_id, location_id=None):
        url = f"{GHL_BASE_URL}/calendars/events/appointments/{ghl_id}"
        headers = self._build_headers(location_id)
        payload = {"appointmentStatus": "cancelled"}

        print("=== GHL Cancel Appointment ===")
        print("URL:", url)
        print("Headers:", headers)
        print("Payload:", payload)
        print("===============================")

        try:
            resp = requests.put(url, headers=headers, json=payload, timeout=15)
            resp.raise_for_status()
            print("✅ Respuesta GHL:", resp.json())
            return resp.json()
        except requests.exceptions.HTTPError as e:
            print("❌ Error GHL:", e.response.status_code, e.response.text)
            raise

    def process_webhook(self, payload):
        print("=== Webhook recibido ===")
        print("Payload completo:", payload)
        print("=======================")

        ghl_id = payload.get("id")
        status = payload.get("appointmentStatus")

        if not ghl_id:
            print("❌ Webhook inválido: falta el ID de la cita GHL")
            raise ValueError("Webhook inválido: falta el ID de la cita GHL")

        integration = AppointmentIntegration.objects.filter(ghl_id=ghl_id).first()
        if integration:
            print(f"🔹 Integración encontrada: appointment_id={integration.appointment_id}, ghl_id={integration.ghl_id}")
            integration.appointment_status = status
            integration.date_updated = timezone.now()
            integration.save(update_fields=["appointment_status", "date_updated"])

            if integration.appointment:
                integration.appointment.appointment_status = (
                    "CANCELADO" if status == "cancelled" else "ACTIVO"
                )
                integration.appointment.updated_at = timezone.now()
                integration.appointment.save(update_fields=["appointment_status", "updated_at"])
                print(f"✅ Cita local actualizada: status={integration.appointment.appointment_status}")
        else:
            print(f"⚠️ No se encontró integración para ghl_id={ghl_id}")
