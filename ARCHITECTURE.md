# Arquitetura do Sistema: Marketing Intelligence

Este documento detalha as decisões arquiteturais, padrões de design e a infraestrutura do sistema completo.

## 1. Visão Geral da Arquitetura

O sistema adota uma **Arquitetura em Camadas (Layered Architecture)** com separação clara entre a lógica de negócios, persistência de dados, processamento em segundo plano e interface do usuário.

### 1.1 Diagrama de Componentes
- **Camada de Apresentação**: Django Templates + Tailwind CSS + Chart.js (Interatividade Client-side via Fetch API).
- **Camada de API (Controller/Service)**: Django Rest Framework (DRF) para comunicação entre o frontend (Dashboard principal) e o backend.
- **Camada de Agente de IA**: Backend em Python integrado com a API do Google Gemini, atuando como um "analista virtual" que consome os dados do banco.
- **Painel de Administração (Backoffice)**: Interface nativa do Django Admin configurada para gerenciamento seguro de usuários e dados inseridos manualmente (reuniões, finanças).
- **Camada de Negócio (Services)**: Lógica de integração (Facebook Ads) e processamento assíncrono (Celery).
- **Camada de Persistência**: PostgreSQL/SQLite para armazenamento estruturado de métricas e transações.

## 2. Modelagem de Dados (Schema)

O banco de dados é dividido em áreas de negócios (Apps Django):

### 2.1 Marketing
- `AdAccount`: Identidade da conta de anúncios.
- `Campaign`: Agrupamento lógico de anúncios.
- `DailyMetric`: Tabela de séries temporais (Time-series) que armazena performance diária (Spend, Impressions, Clicks, Conversions, Revenue).

### 2.2 Vendas
- `Meeting`: Registros de interações comerciais com leads. Atributos: `date`, `source`, `status`, `potential_value`, `closed_value`.

### 2.3 Financeiro
- `Transaction`: Fluxo de caixa categorizado. Atributos: `amount`, `type` (Income/Expense), `category` (Marketing, Ops, etc).

## 3. Integração e ETL (Extract, Transform, Load)

O sistema utiliza **Celery** e **Redis** para garantir que a integração com a API do Facebook Ads não bloqueie o servidor web principal.

- **Periodic Tasks**: Sincronização agendada (ex: a cada 6 horas) para buscar métricas consolidadas do dia anterior.
- **Service Layer**: O `FacebookAdsService` encapsula a complexidade da API do Facebook. Atualmente suporta um modo `MOCK` para desenvolvimento, facilitando a futura troca para chaves de API reais (ou Google Ads/LinkedIn).

## 4. Interfaces e Dashboards

Para garantir uma interface fluida ("Premium Aesthetics") e ferramentas poderosas de gerenciamento, a camada visual é dividida em três frentes:

### 4.1 Dashboard Analítico (Visão Gerencial)
1. O Django renderiza o layout base (Sidebar, Header).
2. O Javascript (Vanilla + Chart.js) realiza chamadas assíncronas ao endpoint `/api/dashboard-summary/`.
3. As métricas de ROAS e CAC são agregadas via SQL (Sum/Avg/Count) diretamente no backend, enviando respostas em milissegundos.

### 4.2 Painel com Agente de IA (Implementado)
Uma camada de inteligência conversacional (Chat) para análise profunda dos dados.
- **Integração LLM**: O app `ai_agent` comunica-se com o modelo Google Gemini 2.5.
- **Interface e Ferramentas**: Através do endpoint `/api/ai/chat/`, o agente recebe o contexto atual (sumarizado pelas funções `get_kpis`, `get_campaign_performance`) e responde a perguntas em linguagem natural como: *"Por que o CAC aumentou este mês?"* ou *"Qual campanha gerou mais reuniões?"*.

### 4.3 Backoffice / Painel de Administração
Área restrita de gestão (acessada via `/admin/`):
- Gerenciamento de usuários e níveis de acesso (RBAC).
- Inserção manual, edição e exclusão de **Reuniões** e **Transações Financeiras**.
- Filtros por data, pesquisa de transações e detalhamento hierárquico.

## 5. Segurança e Escalabilidade

### 5.1 Segurança
- Autenticação JWT (JSON Web Tokens) para endpoints da API.
- Proteção CSRF ativada.
- Controle de Sessão e Senhas criptografadas no banco para o Painel Admin.

### 5.2 Escalabilidade
- **Horizontal**: A aplicação web (Django) pode ser replicada via Docker em serviços como AWS ECS ou Heroku.
- **Workers Independentes**: Os nós do Celery que processam dados do Facebook Ads podem escalar separadamente da aplicação principal para não afetar a experiência do usuário.
