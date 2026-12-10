from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('workspace/', include('workspace.urls')),
    path('users/', include('users.urls')),
    path('market/', include('marketplace.urls')),
]
