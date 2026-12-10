from django.urls import path
from .views import PeyWebhookView

urlpatterns = [
    path('webhook/pey/', PeyWebhookView.as_view(), name='pey-webhook'),
]
