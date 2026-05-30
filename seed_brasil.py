"""
Seed de dados brasileiros realistas para o Marketing Intelligence System.
Execução: python3 seed_brasil.py
"""
import os
import django
import random
from datetime import datetime, timedelta, time
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from marketing.models import AdAccount, Campaign, DailyMetric
from sales.models import Meeting
from finance.models import Transaction
from django.utils import timezone

# ─────────────────────────────────────────────────────
# Limpar dados anteriores
# ─────────────────────────────────────────────────────
def limpar_dados():
    print("🧹 Limpando dados anteriores...")
    DailyMetric.objects.all().delete()
    Campaign.objects.all().delete()
    AdAccount.objects.all().delete()
    Meeting.objects.all().delete()
    Transaction.objects.all().delete()
    print("   ✓ Banco limpo.\n")


# ─────────────────────────────────────────────────────
# 1. MARKETING — Campanhas e Métricas
# ─────────────────────────────────────────────────────
def seed_marketing():
    print("📣 Criando campanhas de marketing...")

    acc, _ = AdAccount.objects.get_or_create(
        fb_account_id="act_axel_001",
        defaults={'name': "Axel Marketing Group — Conta Principal"}
    )

    campanhas = [
        ("Venda Direta — Gestão de Tráfego",   "camp_001", 3.8, 6.5),   # (nome, id, roas_min, roas_max)
        ("Remarketing — Leads Quentes",         "camp_002", 5.0, 9.0),
        ("Topo de Funil — Reconhecimento",      "camp_003", 1.8, 3.5),
        ("Lookalike — Compradores Recentes",    "camp_004", 4.0, 7.5),
        ("Google Ads — Pesquisa Ativa",         "camp_005", 3.2, 6.0),
        ("Instagram — Stories Conversão",       "camp_006", 2.5, 5.5),
    ]

    objs = []
    for nome, fid, roas_min, roas_max in campanhas:
        camp, _ = Campaign.objects.get_or_create(
            fb_campaign_id=fid,
            defaults={'ad_account': acc, 'name': nome, 'status': 'ACTIVE'}
        )
        objs.append((camp, roas_min, roas_max))

    today = timezone.now().date()

    for camp, roas_min, roas_max in objs:
        for i in range(90):
            data = today - timedelta(days=i)
            # Tendência de crescimento nos últimos 30 dias
            trend = 1.0 + max(0, (30 - i)) * 0.008
            spend = Decimal(str(round(random.uniform(150, 850) * trend, 2)))
            clicks = random.randint(300, 4500)
            impressions = clicks * random.randint(8, 25)
            conv = random.randint(3, 22)
            conv_val = spend * Decimal(str(round(random.uniform(roas_min, roas_max), 2)))
            reach = int(impressions * random.uniform(0.6, 0.85))

            DailyMetric.objects.update_or_create(
                campaign=camp,
                date=data,
                defaults={
                    'spend': spend,
                    'impressions': impressions,
                    'clicks': clicks,
                    'conversions': conv,
                    'conversion_value': conv_val,
                    'reach': reach,
                }
            )

    print(f"   ✓ {len(objs)} campanhas | 90 dias de métricas criadas.\n")


# ─────────────────────────────────────────────────────
# 2. REUNIÕES / VENDAS
# ─────────────────────────────────────────────────────
def seed_reunioes():
    print("🤝 Criando reuniões e leads...")

    nomes_leads = [
        "Ricardo Oliveira",    "Fernanda Costa",      "Bruno Mendes",
        "Juliana Carvalho",    "Thiago Rodrigues",     "Amanda Souza",
        "Felipe Martins",      "Camila Ferreira",      "Lucas Almeida",
        "Patrícia Lima",       "Gustavo Pereira",      "Mariana Santos",
        "Rodrigo Nascimento",  "Aline Barbosa",        "Eduardo Gomes",
        "Vanessa Araújo",      "André Ribeiro",        "Débora Cardoso",
        "Marcos Teixeira",     "Beatriz Nunes",        "Leonardo Rocha",
        "Priscila Monteiro",   "Fábio Cavalcanti",     "Tatiane Pinto",
        "Henrique Faria",      "Renata Moreira",       "Carlos Viana",
        "Simone Lopes",        "Rafael Cunha",         "Letícia Duarte",
    ]

    notas_templates = [
        "Lead qualificado via {origem}. Interesse em gestão de tráfego pago.",
        "Cliente de {cidade} busca escalar vendas com Meta Ads.",
        "Dono de e-commerce, faturamento atual ~R$ {fat}k/mês. Potencial alto.",
        "Lead indicado por parceiro. Quer resultado rápido em Google Ads.",
        "Empresa de {segmento}. Orçamento disponível a partir de R$ {orc}k.",
        "Reunião feita via Zoom. Lead interessado em gestão completa de tráfego.",
        "Pequena empresa em {cidade}. Primeiro contato com marketing digital.",
        "Lead com histórico ruim em agências anteriores. Precisar de confiança.",
        "Negócio local em {cidade}. Foco em leads para WhatsApp.",
        "Dono de loja física, quer expandir para vendas online. Ótimo perfil.",
    ]

    cidades = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba",
               "Porto Alegre", "Salvador", "Fortaleza", "Recife", "Manaus", "Goiânia"]
    segmentos = ["odontologia", "estética", "advocacia", "imóveis", "e-commerce",
                 "academia", "clínica médica", "restaurante", "moda", "tecnologia"]
    origens = ["Facebook Ads", "Instagram", "Google Ads", "indicação de parceiro", "busca orgânica"]

    fontes = ['facebook', 'google', 'organic', 'referral', 'facebook',
              'facebook', 'google', 'referral']  # pesos realistas

    status_pesos = [
        ('completed', 38),
        ('scheduled', 25),
        ('canceled',  20),
        ('no_show',   17),
    ]
    status_lista = []
    for s, peso in status_pesos:
        status_lista.extend([s] * peso)

    today = timezone.now()

    for i, nome in enumerate(nomes_leads * 4):  # ~120 reuniões
        dias_atras = random.randint(0, 89)
        hora = time(random.randint(8, 18), random.choice([0, 15, 30, 45]))
        data = today - timedelta(days=dias_atras)
        data = data.replace(hour=hora.hour, minute=hora.minute, second=0, microsecond=0)

        status = random.choice(status_lista)
        valor_potencial = Decimal(str(round(random.uniform(1500, 12000), 2)))
        valor_fechado = valor_potencial if status == 'completed' else Decimal('0.00')

        nota_tmpl = random.choice(notas_templates)
        nota = nota_tmpl.format(
            origem=random.choice(origens),
            cidade=random.choice(cidades),
            fat=random.randint(3, 80),
            segmento=random.choice(segmentos),
            orc=random.randint(2, 15),
        )

        Meeting.objects.create(
            date=data,
            lead_source=random.choice(fontes),
            status=status,
            potential_value=valor_potencial,
            closed_value=valor_fechado,
            notes=f"Lead: {nome}. {nota}",
        )

    total = Meeting.objects.count()
    print(f"   ✓ {total} reuniões criadas.\n")


# ─────────────────────────────────────────────────────
# 3. FINANCEIRO — Receitas e Despesas
# ─────────────────────────────────────────────────────
def seed_financeiro():
    print("💰 Criando lançamentos financeiros...")

    today = timezone.now().date()

    # ── RECEITAS (clientes reais simulados) ──
    clientes = [
        ("Dr. Fábio Dental",           8500,  12000),
        ("Loja Modinha BR",            6000,   9500),
        ("Construtora Horizonte",     12000,  18000),
        ("Clínica Estética Renata",    5000,   8000),
        ("E-commerce VivaFit",        10000,  16000),
        ("Advocacia Mendes & Assoc.",  7000,  11000),
        ("Academia Corpo em Forma",    4500,   7000),
        ("Tech Soluções LTDA",        14000,  22000),
        ("Restaurante Sabor Mineiro",  3500,   6000),
        ("Imobiliária VivaLar",        9000,  14000),
    ]

    descricoes_receita = [
        "Fee mensal de gestão — {cliente}",
        "Pacote tráfego pago — {cliente}",
        "Consultoria estratégica — {cliente}",
        "Gestão Meta Ads + Google — {cliente}",
        "Honorários mensais — {cliente}",
        "Projeto especial — {cliente}",
    ]

    for _ in range(60):
        cliente, vmin, vmax = random.choice(clientes)
        dias = random.randint(0, 89)
        Transaction.objects.create(
            date=today - timedelta(days=dias),
            amount=Decimal(str(round(random.uniform(vmin, vmax), 2))),
            transaction_type='income',
            category='other',
            description=random.choice(descricoes_receita).format(cliente=cliente),
        )

    # ── DESPESAS (categorizadas) ──
    despesas = [
        # (categoria, descricao, min, max)
        ('marketing',    'Impulsionamento Facebook Ads',               800,   3500),
        ('marketing',    'Google Ads — conta interna',                 500,   2000),
        ('marketing',    'Criação de criativos — freela',             400,   1200),
        ('salary',       'Pró-labore sócio Alexandre',               5000,   8000),
        ('salary',       'Salário analista de tráfego',              2800,   3500),
        ('salary',       'Salário copywriter',                       2200,   3000),
        ('salary',       'Salário designer',                         2500,   3200),
        ('software',     'Assinatura ActiveCampaign',                 200,    400),
        ('software',     'Assinatura Hotmart / Kiwify',               150,    300),
        ('software',     'Plataforma de relatórios',                  180,    350),
        ('software',     'Adobe Creative Cloud',                      250,    350),
        ('software',     'Notion + Slack + Zoom Pro',                 120,    220),
        ('operational',  'Aluguel escritório coworking',              1200,  2500),
        ('operational',  'Internet fibra e telefonia',                200,    400),
        ('operational',  'Material de escritório',                    100,    300),
        ('operational',  'Logística e entregas',                      150,    450),
        ('tax',          'Simples Nacional',                          800,   2000),
        ('tax',          'ISS — serviços prestados',                  400,    900),
        ('tax',          'Contador mensal',                           500,    800),
    ]

    for _ in range(100):
        cat, desc, vmin, vmax = random.choice(despesas)
        dias = random.randint(0, 89)
        Transaction.objects.create(
            date=today - timedelta(days=dias),
            amount=Decimal(str(round(random.uniform(vmin, vmax), 2))),
            transaction_type='expense',
            category=cat,
            description=desc,
        )

    receitas = Transaction.objects.filter(transaction_type='income').count()
    despesas_ct = Transaction.objects.filter(transaction_type='expense').count()
    print(f"   ✓ {receitas} receitas e {despesas_ct} despesas criadas.\n")


# ─────────────────────────────────────────────────────
# EXECUÇÃO
# ─────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 55)
    print("  🚀 SEED DE DADOS BRASILEIROS — Axel Marketing Group")
    print("=" * 55 + "\n")

    limpar_dados()
    seed_marketing()
    seed_reunioes()
    seed_financeiro()

    print("=" * 55)
    print("  ✅ Seed concluído! Acesse: http://127.0.0.1:8000/")
    print("=" * 55)
