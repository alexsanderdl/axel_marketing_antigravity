# Marketing Intelligence System

Sistema robusto de análise de dados e gestão de marketing digital, integrando performance de anúncios, eficiência comercial e saúde financeira.

## 🚀 Arquitetura do Sistema

O sistema foi projetado seguindo princípios de modularidade, separação de responsabilidades e escalabilidade.

### Tech Stack
- **Backend**: Django 4.2 + Django Rest Framework (DRF)
- **Database**: PostgreSQL (Suporte completo, rodando em SQLite para demonstração)
- **Task Queue**: Celery + Redis (Processamento assíncrono para ETL e integrações)
- **Frontend**: Dashboard interativo com Tailwind CSS e Chart.js
- **Autenticação**: JWT (JSON Web Tokens) via SimpleJWT

### Módulos Principais
1.  **Marketing (`marketing`)**: Integração com Facebook Ads API. Coleta automática de ROAS, CPC, CPA, CTR e Investimento.
2.  **Vendas/Comercial (`sales`)**: Gestão de reuniões, taxas de conversão de leads e valor potencial de fechamento.
3.  **Financeiro (`finance`)**: Controle de fluxo de caixa, categorização de custos e cálculo automático de indicadores (CAC, Lucro Líquido, Margem).
4.  **API Central (`api`)**: Camada de serialização e endpoints unificados para o dashboard.

## 🛠 Diagrama de Fluxo de Dados

```mermaid
graph TD
    FB_API[Facebook Ads API] -->|ETL via Celery| DB[(PostgreSQL)]
    USER_INPUT[Input Manual: Reuniões/Finanças] -->|Django Forms/API| DB
    DB -->|Aggregations| API_VIEW[Dashboard Summary View]
    API_VIEW -->|JSON| FRONTEND[Dashboard Interativo]
    FRONTEND -->|Visualização| CHART[Chart.js / Tailwind]
```

## 📋 Como Executar

### Pré-requisitos
- Python 3.9+
- Redis (para o Celery)

### Instalação
1. Clone o repositório
2. Crie um ambiente virtual e ative-o.
3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Crie um arquivo `.env` a partir do `.env.example` e defina sua chave GROQ:
   ```bash
   cp .env.example .env
   ```
   Edite `.env` e configure `GROQ_API_KEY`.
5. Execute as migrações:
   ```bash
   python manage.py migrate
   ```
6. (Opcional) Popule o banco com dados de demonstração:
   ```bash
   python seed_data.py
   ```
7. Inicie o servidor:
   ```bash
   python manage.py runserver
   ```

### Iniciando o Celery
Em um terminal separado:
```bash
celery -A config worker -l info
```

## 📊 Indicadores Calculados (KPIs)
- **CAC (Custo de Aquisição de Cliente)**: `Total Marketing Spend / Total Conversions`
- **ROAS (Return on Ad Spend)**: `Total Conversion Value / Total Marketing Spend`
- **Eficiência de Vendas**: `Reuniões Concluídas / Total de Reuniões`
- **Lucro Líquido**: `Total Receita - (Total Despesas + Investimento Marketing)`

---
Desenvolvido com foco em alta performance e design premium.
