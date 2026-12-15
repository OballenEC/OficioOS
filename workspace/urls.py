from django.urls import path
from . import views

urlpatterns = [
    path('api/milestone/<int:milestone_id>/status/', views.milestone_status_api, name='milestone-status'),
    path('how-it-works/', views.how_it_works, name='how_it_works'),
    path('', views.landing_page, name='landing'),
    path('project/<int:project_id>/ai-guide/', views.project_ai_guide, name='project_ai_guide'),
    path('dashboard/', views.professional_dashboard, name='dashboard'),
    path('client-dashboard/', views.client_dashboard, name='client_dashboard'),
    path('project/<int:project_id>/', views.project_detail, name='project_detail'),
    path('inbox/', views.messages_inbox, name='messages_inbox'),
    path('milestone/<int:milestone_id>/complete/', views.complete_milestone, name='complete_milestone'),
    path('pay/milestone/<int:milestone_id>/', views.client_payment_portal, name='payment_portal'),
]
