from django.contrib import admin
from .models import AdAccount, Campaign, DailyMetric

@admin.register(AdAccount)
class AdAccountAdmin(admin.ModelAdmin):
    list_display = ('fb_account_id', 'name', 'created_at')
    search_fields = ('fb_account_id', 'name')
    list_filter = ('created_at',)

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('fb_campaign_id', 'name', 'ad_account', 'status')
    search_fields = ('fb_campaign_id', 'name')
    list_filter = ('status', 'ad_account')

@admin.register(DailyMetric)
class DailyMetricAdmin(admin.ModelAdmin):
    list_display = ('date', 'campaign', 'spend', 'impressions', 'clicks', 'conversions')
    list_filter = ('date', 'campaign__ad_account')
    search_fields = ('campaign__name',)
    date_hierarchy = 'date'
