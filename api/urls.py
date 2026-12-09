from django.urls import path
from .views import StructureWorkOrderView, GenerateCodiQRView, PeyWebhookView

urlpatterns = [
    path('structure/', StructureWorkOrderView.as_view(), name='structure-work-order'),
    path('orders/<int:order_id>/codi-qr/', GenerateCodiQRView.as_view(), name='generate-codi-qr'),
    path('webhook/pey/', PeyWebhookView.as_view(), name='pey-webhook'),
]
