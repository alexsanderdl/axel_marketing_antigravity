from django.db import models

class AdAccount(models.Model):
    name = models.CharField("Nome", max_length=255)
    fb_account_id = models.CharField("ID da Conta (FB)", max_length=100, unique=True)
    created_at = models.DateTimeField("Data de Criação", auto_now_add=True)

    class Meta:
        verbose_name = "Conta de Anúncios"
        verbose_name_plural = "Contas de Anúncios"

    def __str__(self):
        return self.name

class Campaign(models.Model):
    ad_account = models.ForeignKey(AdAccount, on_delete=models.CASCADE, related_name='campaigns', verbose_name="Conta")
    name = models.CharField("Nome da Campanha", max_length=255)
    fb_campaign_id = models.CharField("ID da Campanha (FB)", max_length=100, unique=True)
    status = models.CharField("Status", max_length=50)

    class Meta:
        verbose_name = "Campanha"
        verbose_name_plural = "Campanhas"

    def __str__(self):
        return self.name

class DailyMetric(models.Model):
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='metrics', verbose_name="Campanha")
    date = models.DateField("Data")
    spend = models.DecimalField("Investimento", max_digits=12, decimal_places=2, default=0)
    impressions = models.IntegerField("Impressões", default=0)
    clicks = models.IntegerField("Cliques", default=0)
    conversions = models.IntegerField("Conversões", default=0)
    conversion_value = models.DecimalField("Valor de Conversão", max_digits=12, decimal_places=2, default=0)
    reach = models.IntegerField("Alcance", default=0)
    
    class Meta:
        verbose_name = "Métrica Diária"
        verbose_name_plural = "Métricas Diárias"
        unique_together = ('campaign', 'date')
        ordering = ['-date']

    @property
    def ctr(self):
        if self.impressions > 0:
            return (self.clicks / self.impressions) * 100
        return 0

    @property
    def cpc(self):
        if self.clicks > 0:
            return self.spend / self.clicks
        return 0

    @property
    def cpa(self):
        if self.conversions > 0:
            return self.spend / self.conversions
        return 0

    @property
    def roas(self):
        if self.spend > 0:
            return self.conversion_value / self.spend
        return 0

    def __str__(self):
        return f"{self.campaign.name} - {self.date}"
