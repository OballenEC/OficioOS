from django.db import models

class CatalogItem(models.Model):
    name = models.CharField(max_length=255)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_labor = models.BooleanField(default=False, help_text='True si es mano de obra, False si es material')

    def __str__(self):
        return f'{self.name} - $'

class WorkOrder(models.Model):
    client_name = models.CharField(max_length=255, default='Cliente Desconocido')
    raw_description = models.TextField(help_text='Texto original del cliente')
    structured_description = models.TextField(blank=True, help_text='JSON estructurado por la IA')
    status = models.CharField(max_length=20, default='PENDING')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Orden {self.id} - {self.client_name} (Estado: {self.status})'
