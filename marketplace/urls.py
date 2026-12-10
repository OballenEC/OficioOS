from django.urls import path
from . import views

urlpatterns = [
    path('board/', views.job_board, name='job_board'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('accept/<int:proposal_id>/', views.accept_proposal, name='accept_proposal'),
]
