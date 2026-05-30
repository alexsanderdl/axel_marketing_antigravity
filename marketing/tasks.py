from celery import shared_task
from .services import FacebookAdsService
from .models import AdAccount

@shared_task
def sync_all_ad_accounts_metrics():
    """
    Task to sync metrics for all registered ad accounts.
    """
    service = FacebookAdsService(use_mock=True) # Default to mock for now
    ad_accounts = AdAccount.objects.all()
    
    for account in ad_accounts:
        service.sync_daily_metrics(account.fb_account_id, days=1)
    
    return f"Synced {ad_accounts.count()} accounts."

@shared_task
def full_history_sync(ad_account_id, days=30):
    service = FacebookAdsService(use_mock=True)
    service.sync_daily_metrics(ad_account_id, days=days)
    return f"Synced history for {ad_account_id}."
