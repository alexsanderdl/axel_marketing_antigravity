from django.db.models import Sum, Count, Q
from marketing.models import DailyMetric, Campaign
from sales.models import Meeting
from finance.models import Transaction

def get_kpis():
    """Retrieves high-level KPIs including Marketing Spend, Conversions, ROAS, Sales Meetings, and Net Profit."""
    marketing_stats = DailyMetric.objects.aggregate(
        total_spend=Sum('spend'),
        total_conversions=Sum('conversions'),
        total_conv_value=Sum('conversion_value')
    )
    
    sales_stats = Meeting.objects.aggregate(
        total_meetings=Count('id'),
        completed_meetings=Count('id', filter=Q(status='completed'))
    )
    
    finance_stats = Transaction.objects.aggregate(
        total_income=Sum('amount', filter=Q(type='income')),
        total_expense=Sum('amount', filter=Q(type='expense'))
    )

    total_spend = marketing_stats['total_spend'] or 0
    total_conv_value = marketing_stats['total_conv_value'] or 0
    roas = total_conv_value / total_spend if total_spend > 0 else 0
    net_profit = (finance_stats['total_income'] or 0) - (finance_stats['total_expense'] or 0)

    return {
        "total_marketing_spend": float(total_spend),
        "total_conversions": marketing_stats['total_conversions'] or 0,
        "roas": float(roas),
        "total_meetings": sales_stats['total_meetings'] or 0,
        "completed_meetings": sales_stats['completed_meetings'] or 0,
        "net_profit": float(net_profit)
    }

def get_campaign_performance(campaign_name=None):
    """Retrieves performance metrics for marketing campaigns. Can filter by campaign_name if provided."""
    qs = Campaign.objects.all()
    if campaign_name:
        qs = qs.filter(name__icontains=campaign_name)
    
    results = []
    for camp in qs:
        stats = camp.metrics.aggregate(
            total_spend=Sum('spend'),
            total_conversions=Sum('conversions'),
            total_clicks=Sum('clicks')
        )
        results.append({
            "campaign_name": camp.name,
            "status": camp.status,
            "total_spend": float(stats['total_spend'] or 0),
            "total_conversions": stats['total_conversions'] or 0,
            "total_clicks": stats['total_clicks'] or 0
        })
    return results

def get_recent_transactions(limit=5):
    """Retrieves the most recent financial transactions."""
    transactions = Transaction.objects.order_by('-date')[:limit]
    return [
        {
            "date": t.date.strftime("%Y-%m-%d"),
            "amount": float(t.amount),
            "type": t.type,
            "category": t.category,
            "description": t.description
        }
        for t in transactions
    ]
