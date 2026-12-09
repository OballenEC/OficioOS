from django.contrib import admin
from .models import CatalogItem, WorkOrder

admin.site.register(CatalogItem)
admin.site.register(WorkOrder)
