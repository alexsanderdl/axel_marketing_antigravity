import os
import django
import random
from datetime import datetime, timedelta
from decimal import Decimal

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from marketing.models import AdAccount, Campaign, DailyMetric
from sales.models import Meeting
from finance.models import Transaction
from django.utils import timezone

def seed_all():
    print("Iniciando populacao massiva de dados ficticios (90 dias)...")
    
    # 2. Criar ou Obter Conta de Anuncios
    acc, _ = AdAccount.objects.get_or_create(
        fb_account_id="act_123456789",
        defaults={'name': "Axel Marketing Principal"}
    )

    # 3. Criar ou Obter Campanhas
    campaigns_data = [
        ("Venda Direta - Perfumes", "camp_001"),
        ("Remarketing - Carrinho", "camp_002"),
        ("Topo de Funil - Branding", "camp_003"),
        ("Lookalike - Compradores", "camp_004"),
    ]
    
    campaign_objs = []
    for name, fb_id in campaigns_data:
        camp, _ = Campaign.objects.get_or_create(
            fb_campaign_id=fb_id,
            defaults={'ad_account': acc, 'name': name, 'status': 'ACTIVE'}
        )
        campaign_objs.append(camp)

    # 4. Gerar Metricas Diarias (Ultimos 90 dias)
    today = timezone.now().date()
    for camp in campaign_objs:
        for i in range(90):
            date = today - timedelta(days=i)
            # Tendencia de crescimento leve
            growth_factor = 1 + (90 - i) / 200
            spend = Decimal(random.uniform(80, 400)) * Decimal(growth_factor)
            conv = random.randint(2, 15)
            conv_val = spend * Decimal(random.uniform(2.5, 7))
            
            DailyMetric.objects.update_or_create(
                campaign=camp,
                date=date,
                defaults={
                    'spend': spend,
                    'impressions': random.randint(10000, 50000),
                    'clicks': random.randint(500, 3000),
                    'conversions': conv,
                    'conversion_value': conv_val,
                    'reach': random.randint(8000, 30000)
                }
            )

    # 5. Gerar Reunicoes (Volume maior)
    lead_sources = ['facebook', 'google', 'organic', 'referral', 'instagram']
    statuses = ['completed', 'scheduled', 'canceled', 'no_show']
    
    for _ in range(120):
        days_ago = random.randint(0, 90)
        potential = Decimal(random.uniform(800, 6000))
        status = random.choice(statuses)
        closed = potential if status == 'completed' else 0
        
        Meeting.objects.create(
            date=timezone.now() - timedelta(days=days_ago),
            lead_source=random.choice(lead_sources),
            status=status,
            potential_value=potential,
            closed_value=closed,
            notes="Lead gerado via campanha de performance Axel."
        )

    # 6. Gerar Financeiro (Fluxo de caixa completo)
    categories = ['marketing', 'operational', 'salary', 'software', 'tax', 'rent', 'cloud']
    
    # Incomes
    for _ in range(50):
        Transaction.objects.create(
            date=today - timedelta(days=random.randint(0, 90)),
            amount=Decimal(random.uniform(3000, 15000)),
            transaction_type='income',
            category='other',
            description="Faturamento Cliente / Projeto"
        )
    
    # Expenses
    for _ in range(80):
        Transaction.objects.create(
            date=today - timedelta(days=random.randint(0, 90)),
            amount=Decimal(random.uniform(200, 4000)),
            transaction_type='expense',
            category=random.choice(categories),
            description="Pagamento de fornecedor / Custo fixo"
        )

    print("Populacao de 90 dias concluida com sucesso!")

if __name__ == "__main__":
    seed_all()
