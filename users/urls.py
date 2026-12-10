from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.public_profile, name='public_profile'),
]
