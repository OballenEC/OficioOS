from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.professional_dashboard, name='dashboard'),
    path('pay/<int:project_id>/', views.client_payment_portal, name='payment_portal'),
    path('milestone/<int:milestone_id>/complete/', views.complete_milestone, name='complete_milestone'),
]

