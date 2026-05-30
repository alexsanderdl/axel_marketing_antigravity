from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AdAccountViewSet, CampaignViewSet, DailyMetricViewSet,
    MeetingViewSet, TransactionViewSet, DashboardSummaryView
)

router = DefaultRouter()
router.register(r'ad-accounts', AdAccountViewSet)
router.register(r'campaigns', CampaignViewSet)
router.register(r'metrics', DailyMetricViewSet)
router.register(r'meetings', MeetingViewSet)
router.register(r'transactions', TransactionViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('dashboard-summary/', DashboardSummaryView.as_view(), name='dashboard-summary'),
]
