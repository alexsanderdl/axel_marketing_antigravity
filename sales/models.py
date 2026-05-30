from django.db import models

class Meeting(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Agendada'),
        ('completed', 'Concluída / Vendida'),
        ('canceled', 'Cancelada'),
        ('no_show', 'Falta (No-show)'),
    ]
    
    SOURCE_CHOICES = [
        ('facebook', 'Facebook Ads'),
        ('google', 'Google Ads'),
        ('organic', 'Orgânico'),
        ('referral', 'Indicação'),
        ('other', 'Outro'),
    ]

    date = models.DateTimeField("Data e Hora")
    lead_source = models.CharField("Origem do Lead", max_length=50, choices=SOURCE_CHOICES)
    status = models.CharField("Status", max_length=20, choices=STATUS_CHOICES, default='scheduled')
    potential_value = models.DecimalField("Valor Estimado", max_digits=12, decimal_places=2, default=0)
    closed_value = models.DecimalField("Valor Fechado (Venda)", max_digits=12, decimal_places=2, default=0)
    notes = models.TextField("Notas / Observações", blank=True, null=True)
    created_at = models.DateTimeField("Criado em", auto_now_add=True)

    class Meta:
        verbose_name = "Reunião"
        verbose_name_plural = "Reuniões"

    def __str__(self):
        return f"Reunião {self.id} - {self.date.date()} - {self.get_status_display()}"
