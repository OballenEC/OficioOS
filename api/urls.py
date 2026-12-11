from django.urls import path
from .views import PeyWebhookView, WordPressJobCreateView

urlpatterns = [
    path('webhook/pey/', PeyWebhookView.as_view(), name='pey-webhook'),
    path('v1/wordpress/jobs/', WordPressJobCreateView.as_view(), name='wordpress-job-create'),
]