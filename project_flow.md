# Fluxo do Projeto e Arquitetura: Marketing Intelligence System

Abaixo estão os diagramas que detalham o "plano de voo" e a arquitetura do sistema sob diferentes perspectivas: Arquitetura Geral, Ingestão de Dados e Jornada do Usuário (incluindo IA e Administração).

## 1. Fluxo de Arquitetura do Sistema (System Architecture)

Este diagrama mostra como os componentes do sistema se comunicam entre si.

```mermaid
architecture-beta
    group frontend(internet)[Frontend & Dashboards]
    group backend(server)[Backend - Django (API & Admin)]
    group async(server)[Asynchronous Processing]
    group database(database)[Data Storage]

    service browser(internet)[Web Browser] in frontend
    service api(server)[Django REST API] in backend
    service ai(server)[AI Agent API (Chat)] in backend
    service core(server)[Django Dashboards] in backend
    service admin(server)[Django Admin Panel] in backend
    service celery(server)[Celery Worker (ETL)] in async
    service redis(database)[Redis Broker] in async
    service pg(database)[PostgreSQL] in database
    service fb(cloud)[Facebook Ads API]
    service llm(cloud)[Gemini LLM API]

    browser:R --> L:api
    browser:R --> L:ai
    browser:R --> L:core
    browser:R --> L:admin
    
    api:R --> L:pg
    ai:R --> L:pg
    ai:T --> B:llm
    core:R --> L:pg
    admin:R --> L:pg
    
    celery:L --> R:redis
    celery:R --> L:pg
    celery:T --> B:fb
```

## 2. Fluxo de Ingestão de Dados (Data Ingestion Pipeline)

Este diagrama de sequência detalha como os dados de marketing são coletados automaticamente.

```mermaid
sequenceDiagram
    participant Scheduler as Celery Beat (Agendador)
    participant Task as Celery Worker (ETL)
    participant FB_API as Facebook Ads API
    participant DB as Banco de Dados (PostgreSQL)

    Note over Scheduler,DB: Fluxo de atualização de métricas em Backgound

    Scheduler->>Task: Dispara `sync_all_ad_accounts_metrics()`
    activate Task
    Task->>DB: Busca contas de anúncio ativas
    DB-->>Task: Retorna lista de contas
    
    loop Para cada conta de anúncio
        Task->>FB_API: Requisição para /insights (Spend, Clicks, etc)
        activate FB_API
        FB_API-->>Task: Retorna JSON com métricas
        deactivate FB_API
        
        Task->>Task: Transforma e limpa dados (Transform)
        Task->>DB: Salva/Atualiza registros em `DailyMetric` (Load)
    end
    
    Task-->>Scheduler: Tarefa concluída
    deactivate Task
```

## 3. Fluxo de Interação e Jornada do Usuário (User Journey)

Este fluxograma mostra como as diferentes interfaces (Dashboard, Chat de IA e Backoffice) se interligam ao banco de dados.

```mermaid
graph TD
    A([Acesso ao Sistema]) --> B{Usuário é Administrador?}
    
    %% Fluxo de Backoffice %%
    B -- Sim (Acesso Total) --> T[Acesso ao Admin / Backoffice]
    T --> U[Autenticação de Superusuário]
    U --> V[Gerenciamento de Contas e Usuários]
    U --> W[Inserção Manual de Dados (Vendas, Finanças, Reuniões)]
    V --> DB1[(Banco de Dados)]
    W --> DB1
    
    %% Fluxo do Usuário Padrão / Gestor %%
    B -- Gestor (Visualização) --> E[Dashboard Principal]
    
    E --> F[Visualizar KPIs Consolidados]
    E --> G[Visualizar Gráficos de Performance (Chart.js)]
    E --> H[Visualizar Funil de Conversão]
    
    E --> Q[Painel do Agente de IA]
    Q --> R[Fazer Perguntas de Negócios via Chat]
    R --> S[LLM processa métricas em tempo real e gera Resposta com Insights]
    
    %% Integração com Banco de Dados %%
    DB1 -->|Fornece Dados Agregados (Sum/Avg)| E
    DB1 -->|Fornece Contexto para a IA| S
```

## 4. Resumo do Motor de Cálculo de ROI

O núcleo de valor do sistema ocorre no cruzamento das informações injetadas pelos módulos:

1.  **Custo Total (Marketing)** = Soma do *Spend* (`DailyMetric`) + Despesas Operacionais de Marketing (`Transaction`).
2.  **Conversões (Marketing)** = Soma de *Conversions* (`DailyMetric`).
3.  **Vendas (Sales)** = Soma do *Closed Value* das reuniões (`Meeting` onde status='completed').
4.  **Custo de Aquisição (CAC)** = Custo Total / Número de Vendas (reuniões fechadas).
5.  **Retorno do Investimento (ROAS)** = Vendas / Custo Total.
6.  **Lucro Líquido (Finance)** = Receitas Totais - Despesas Totais.
