import random
from datetime import datetime, timedelta
from django.conf import settings
from .models import AdAccount, Campaign, DailyMetric

class FacebookAdsService:
    """
    Service to interact with Facebook Ads API.
    Includes a mock mode for development.
    """
    
    def __init__(self, use_mock=True):
        self.use_mock = use_mock
        if not use_mock:
            from facebook_business.api import FacebookAdsApi
            # Initialize FB API here with settings
            pass

    def sync_daily_metrics(self, ad_account_id, days=7):
        if self.use_mock:
            return self._mock_sync_daily_metrics(ad_account_id, days)
        
        # Real FB API logic would go here
        # 1. Fetch campaigns
        # 2. Fetch insights for each campaign
        # 3. Update or Create DailyMetric records
        return []

    def _mock_sync_daily_metrics(self, ad_account_id, days):
        ad_account = AdAccount.objects.get(fb_account_id=ad_account_id)
        campaigns = ad_account.campaigns.all()
        
        if not campaigns.exists():
            # Create some mock campaigns if none exist
            for i in range(3):
                Campaign.objects.get_or_create(
                    ad_account=ad_account,
                    fb_campaign_id=f"mock_camp_{i}",
                    defaults={'name': f"Mock Campaign {i}", 'status': 'ACTIVE'}
                )
            campaigns = ad_account.campaigns.all()

        results = []
        end_date = datetime.now().date()
        for i in range(days):
            current_date = end_date - timedelta(days=i)
            for campaign in campaigns:
                spend = random.uniform(50, 500)
                clicks = random.randint(100, 1000)
                impressions = clicks * random.randint(10, 50)
                conversions = int(clicks * random.uniform(0.01, 0.05))
                conv_value = conversions * random.uniform(50, 150)

                metric, created = DailyMetric.objects.update_or_create(
                    campaign=campaign,
                    date=current_date,
                    defaults={
                        'spend': spend,
                        'clicks': clicks,
                        'impressions': impressions,
                        'conversions': conversions,
                        'conversion_value': conv_value,
                        'reach': impressions - random.randint(0, 100)
                    }
                )
                results.append(metric)
        
        return results
