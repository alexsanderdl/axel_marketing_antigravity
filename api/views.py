from rest_framework import viewsets, permissions
from marketing.models import AdAccount, Campaign, DailyMetric
from sales.models import Meeting
from finance.models import Transaction
from django.db.models import Sum, Avg, Count, Q, Max, F
from django.db import models
from django.db.models.functions import Cast
from rest_framework.views import APIView
from rest_framework.response import Response
import datetime
from django.utils import timezone
from .serializers import (
    AdAccountSerializer, CampaignSerializer, DailyMetricSerializer,
    MeetingSerializer, TransactionSerializer
)

class AdAccountViewSet(viewsets.ModelViewSet):
    queryset = AdAccount.objects.all()
    serializer_class = AdAccountSerializer

class CampaignViewSet(viewsets.ModelViewSet):
    queryset = Campaign.objects.all()
    serializer_class = CampaignSerializer
    filterset_fields = ['ad_account', 'status']

class DailyMetricViewSet(viewsets.ModelViewSet):
    queryset = DailyMetric.objects.all()
    serializer_class = DailyMetricSerializer
    filterset_fields = ['campaign', 'date']

class MeetingViewSet(viewsets.ModelViewSet):
    queryset = Meeting.objects.all()
    serializer_class = MeetingSerializer
    filterset_fields = ['status', 'lead_source']

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    filterset_fields = ['transaction_type', 'category']

class DashboardSummaryView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        days = request.query_params.get('days', '30')
        today = timezone.now().date()
        
        if days == 'max':
            start_date = datetime.date(2000, 1, 1)
        else:
            try:
                days_int = int(days)
                start_date = today if days_int == 0 else today - datetime.timedelta(days=days_int)
            except:
                start_date = today - datetime.timedelta(days=30)

        # Base Filters
        marketing_qs = DailyMetric.objects.filter(date__gte=start_date)
        sales_qs = Meeting.objects.filter(date__date__gte=start_date)
        finance_qs = Transaction.objects.filter(date__gte=start_date)

        # 1. Marketing Data
        marketing_stats = marketing_qs.aggregate(
            total_spend=Sum('spend'),
            total_conversions=Sum('conversions'),
            total_clicks=Sum('clicks'),
            total_conv_value=Sum('conversion_value')
        )
        
        best_campaign = Campaign.objects.annotate(
            c_spend=Sum('metrics__spend'),
            c_conv_val=Sum('metrics__conversion_value')
        ).filter(c_spend__gt=0).annotate(
            total_roas=F('c_conv_val') / F('c_spend')
        ).order_by('-total_roas').first()

        # 2. Sales Data
        sales_stats = sales_qs.aggregate(
            total_meetings=Count('id'),
            completed_meetings=Count('id', filter=Q(status='completed')),
            total_potential=Sum('potential_value'),
            total_closed=Sum('closed_value')
        )
        
        # 3. Finance Data
        finance_stats = finance_qs.aggregate(
            total_income=Sum('amount', filter=Q(transaction_type='income')),
            total_expense=Sum('amount', filter=Q(transaction_type='expense'))
        )
        
        # 4. Charts Logic
        try:
            days_int = int(days) if days != 'max' else 30
            chart_days = min(max(days_int, 7), 30)
        except:
            chart_days = 7

        labels = []
        marketing_chart = []
        sales_chart = []
        finance_chart = []
        
        for i in range(chart_days - 1, -1, -1):
            d = today - datetime.timedelta(days=i)
            labels.append(d.strftime('%d/%m'))
            marketing_chart.append(float(marketing_qs.filter(date=d).aggregate(Sum('spend'))['spend__sum'] or 0))
            sales_chart.append(sales_qs.filter(date__date=d).count())
            finance_chart.append(float(finance_qs.filter(date=d, transaction_type='income').aggregate(Sum('amount'))['amount__sum'] or 0))

        # Fix Decimal / Float type mismatch
        t_spend = float(marketing_stats['total_spend'] or 0)
        t_conv_val = float(marketing_stats['total_conv_value'] or 0)
        t_convs = int(marketing_stats['total_conversions'] or 0)

        return Response({
            'marketing': {
                'spend': t_spend,
                'conversions': t_convs,
                'clicks': int(marketing_stats['total_clicks'] or 0),
                'roas': float(t_conv_val / t_spend if t_spend > 0 else 0),
                'cac': float(t_spend / t_convs if t_convs > 0 else 0),
                'best_campaign': best_campaign.name if best_campaign else "N/A",
                'chart': marketing_chart
            },
            'sales': {
                'total': int(sales_stats['total_meetings'] or 0),
                'completed': int(sales_stats['completed_meetings'] or 0),
                'conv_rate': float((sales_stats['completed_meetings'] or 0) / (sales_stats['total_meetings'] or 1) * 100),
                'potential': float(sales_stats['total_potential'] or 0),
                'closed': float(sales_stats['total_closed'] or 0),
                'chart': sales_chart
            },
            'finance': {
                'income': float(finance_stats['total_income'] or 0),
                'expense': float(finance_stats['total_expense'] or 0),
                'profit': float((finance_stats['total_income'] or 0) - (finance_stats['total_expense'] or 0)),
                'chart': finance_chart
            },
            'labels': labels
        })
