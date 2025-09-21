# appointments_status/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views.appointment import AppointmentViewSet
from .views.appointment_status import AppointmentStatusViewSet
from .views.ticket import TicketViewSet
from .views.appointment_ghl import AppointmentWebhookView, AppointmentCreateView

router = DefaultRouter()
router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'appointment-statuses', AppointmentStatusViewSet, basename='appointment-status')
router.register(r'tickets', TicketViewSet, basename='ticket')

app_name = 'appointments_status'

urlpatterns = [
    # Endpoints estándar bajo /api/appointments/
    path('', include(router.urls)),

    # Webhook GHL
    path('webhooks/ghl/', AppointmentWebhookView.as_view(), name='ghl-webhook'),

    # Endpoint público para crear/actualizar/cancelar citas
    path('create/', AppointmentCreateView.as_view(), name='appointment-create'),
]
