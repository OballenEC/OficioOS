from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/client/', views.register_view, {'role': 'client'}, name='register_client'),
    path('register/professional/', views.register_view, {'role': 'professional'}, name='register_professional'),
    path('register/', views.register_view, {'role': 'client'}, name='register'),
    path('portfolio/add/', views.add_portfolio_item, name='add_portfolio'),
    path('portfolio/delete/<int:item_id>/', views.delete_portfolio_item, name='delete_portfolio'),
    path('credential/add/', views.add_credential, name='add_credential'),
    path('login/', auth_views.LoginView.as_view(template_name='users/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('profile/', views.professional_profile, name='my_profile'),
    path('profile/<int:user_id>/', views.professional_profile, name='professional_profile'),
    path('profile/edit/', views.edit_professional_profile, name='edit_professional_profile'),
    path('client/', views.client_profile, name='my_client_profile'),
    path('client/<int:user_id>/', views.client_profile, name='client_profile'),
    path('client/edit/', views.edit_client_profile, name='edit_client_profile'),
    path('talent/', views.talent_search, name='talent_search'),
    path('invite/<int:user_id>/', views.invite_professional, name='invite_professional'),
]
