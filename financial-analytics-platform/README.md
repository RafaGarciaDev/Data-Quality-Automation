# 📊 Financial Analytics Platform

> Modern Data Stack project for financial data analytics - Portfolio Project

## 🎯 Objetivo do Projeto

Plataforma end-to-end de analytics engineering para análise de dados financeiros, demonstrando competências em:
- Ingestão automatizada de dados de múltiplas fontes
- Modelagem dimensional e transformações com dbt
- Implementação de métricas de negócio (ROI, Sharpe Ratio, Portfolio Performance)
- Data quality e governança
- Visualização e insights acionáveis

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                              │
│  • Stock Market API (Alpha Vantage/Yahoo Finance)               │
│  • Cryptocurrency API (CoinGecko)                               │
│  • Economic Indicators (FRED API)                               │
│  • Transaction Data (CSV/PostgreSQL)                            │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                    INGESTION LAYER (Airbyte)                     │
│  • Connectors configurados para cada fonte                      │
│  • Scheduling e retry logic                                     │
│  • Change Data Capture (CDC)                                    │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              RAW DATA LAYER (BigQuery/Snowflake)                │
│  Schema: raw_financial                                          │
│  • raw_stock_prices                                             │
│  • raw_crypto_prices                                            │
│  • raw_transactions                                             │
│  • raw_economic_indicators                                      │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              TRANSFORMATION LAYER (dbt)                          │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ STAGING MODELS (1:1 com source, limpeza básica)         │  │
│  │ • stg_stock_prices                                       │  │
│  │ • stg_crypto_prices                                      │  │
│  │ • stg_transactions                                       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼─────────────────────────────────────┐  │
│  │ INTERMEDIATE MODELS (lógica de negócio)                 │  │
│  │ • int_daily_returns                                      │  │
│  │ • int_portfolio_positions                                │  │
│  │ • int_risk_metrics                                       │  │
│  └────────────────────┬─────────────────────────────────────┘  │
│                       │                                          │
│  ┌────────────────────▼─────────────────────────────────────┐  │
│  │ MART MODELS (dimensional, otimizado para BI)            │  │
│  │ • fct_transactions                                       │  │
│  │ • fct_daily_portfolio_performance                        │  │
│  │ • dim_assets                                             │  │
│  │ • dim_dates                                              │  │
│  │ • metrics_portfolio_summary                              │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                  VISUALIZATION LAYER                             │
│  • Metabase / Looker / Tableau                                  │
│  • Dashboards: Portfolio Performance, Risk Analysis, P&L        │
└─────────────────────────────────────────────────────────────────┘
```

## 🛠️ Tech Stack

| Camada | Tecnologia | Propósito |
|--------|-----------|-----------|
| **Ingestão** | Airbyte | ETL/ELT de múltiplas fontes |
| **Data Warehouse** | BigQuery ou Snowflake | Armazenamento e processamento |
| **Transformação** | dbt Core/Cloud | Modelagem e transformação SQL |
| **Orquestração** | dbt Cloud / Airflow | Scheduling e workflow |
| **Visualização** | Metabase / Looker | Dashboards e relatórios |
| **Versionamento** | Git/GitHub | Controle de versão |
| **Testes** | dbt tests + Great Expectations | Data quality |
| **Documentação** | dbt docs | Catálogo de dados |

## 📁 Estrutura do Projeto

```
financial-analytics-platform/
├── README.md                          # Este arquivo
├── architecture/
│   ├── data_model.md                  # Modelagem dimensional
│   ├── tech_decisions.md              # ADRs (Architecture Decision Records)
│   └── diagrams/                      # Diagramas de arquitetura
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml.example
│   ├── models/
│   │   ├── staging/                   # Modelos staging
│   │   ├── intermediate/              # Modelos intermediários
│   │   └── marts/                     # Modelos finais (facts & dims)
│   ├── macros/                        # Macros customizadas
│   ├── tests/                         # Testes customizados
│   ├── seeds/                         # Dados estáticos (CSVs)
│   └── analyses/                      # Queries ad-hoc
├── airbyte/
│   ├── connections/                   # Configurações de conexões
│   └── custom_connectors/             # Conectores customizados
├── orchestration/
│   ├── airflow/                       # DAGs do Airflow
│   └── dbt_cloud/                     # Jobs do dbt Cloud
├── sample_data/                       # Dados de exemplo para testes
├── dashboards/                        # Exports de dashboards
└── documentation/
    ├── setup_guide.md                 # Guia de instalação
    ├── data_dictionary.md             # Dicionário de dados
    └── metrics_catalog.md             # Catálogo de métricas
```

## 🚀 Quick Start

### Pré-requisitos

- Python 3.8+
- Conta no BigQuery ou Snowflake (free tier)
- Docker (para Airbyte)
- Git

### 1. Setup do Data Warehouse

**BigQuery:**
```bash
# Criar projeto no GCP
gcloud projects create financial-analytics-[YOUR-ID]
gcloud config set project financial-analytics-[YOUR-ID]

# Habilitar APIs
gcloud services enable bigquery.googleapis.com

# Criar datasets
bq mk --dataset --location=US raw_financial
bq mk --dataset --location=US staging
bq mk --dataset --location=US analytics
```

**Snowflake:**
```sql
-- Criar warehouse, database e schemas
CREATE WAREHOUSE analytics_wh WITH WAREHOUSE_SIZE = 'X-SMALL';
CREATE DATABASE financial_analytics;
CREATE SCHEMA raw_financial;
CREATE SCHEMA staging;
CREATE SCHEMA analytics;
```

### 2. Setup do dbt

```bash
# Instalar dbt
pip install dbt-bigquery  # ou dbt-snowflake

# Clonar o projeto
cd dbt_project

# Configurar profiles.yml
cp profiles.yml.example ~/.dbt/profiles.yml
# Editar ~/.dbt/profiles.yml com suas credenciais

# Testar conexão
dbt debug

# Instalar dependências
dbt deps

# Executar modelos
dbt run

# Executar testes
dbt test

# Gerar documentação
dbt docs generate
dbt docs serve
```

### 3. Setup do Airbyte

```bash
# Instalar Airbyte via Docker
git clone https://github.com/airbytehq/airbyte.git
cd airbyte
docker-compose up

# Acessar http://localhost:8000
# Configurar connections conforme documentação em airbyte/
```

## 📊 Métricas Implementadas

### Portfolio Performance
- **Total Return**: Retorno total do portfolio
- **CAGR**: Compound Annual Growth Rate
- **Sharpe Ratio**: Retorno ajustado ao risco
- **Max Drawdown**: Maior perda peak-to-trough
- **Win Rate**: % de trades lucrativos

### Risk Metrics
- **VaR (Value at Risk)**: Perda máxima esperada com X% de confiança
- **Beta**: Volatilidade relativa ao mercado
- **Standard Deviation**: Volatilidade histórica
- **Correlation Matrix**: Correlações entre ativos

### Transaction Analytics
- **P&L por Asset**: Lucro/Prejuízo por ativo
- **Turnover Rate**: Taxa de rotatividade do portfolio
- **Cost Basis**: Custo médio ponderado
- **Realized vs Unrealized Gains**: Ganhos realizados vs não realizados

## 🧪 Testes e Data Quality

O projeto implementa múltiplas camadas de testes:

1. **Schema Tests (dbt)**: unique, not_null, accepted_values, relationships
2. **Data Tests (dbt)**: testes customizados de lógica de negócio
3. **Great Expectations**: validações estatísticas e distribuições
4. **Freshness Tests**: garantir que dados estão atualizados

## 📖 Documentação

- **dbt Docs**: Documentação automática de todos os modelos, colunas e linhagem
- **Data Dictionary**: Definições de negócio para todas as entidades
- **Metrics Catalog**: Definições e fórmulas de todas as métricas
- **Runbook**: Procedimentos operacionais e troubleshooting

## 🎓 Conceitos Demonstrados

Este projeto demonstra competências em:

✅ **Analytics Engineering**
- Modelagem dimensional (Star Schema)
- Slowly Changing Dimensions (SCD Type 2)
- Incremental models para performance
- Data lineage e impacto de mudanças

✅ **Data Quality**
- Testes automatizados em múltiplas camadas
- Validações de integridade referencial
- Monitoramento de freshness

✅ **Modern Data Stack**
- ELT vs ETL
- Cloud data warehouses
- SQL-based transformations
- Version control para data

✅ **Best Practices**
- DRY principle (macros e jinja)
- Modular design
- Documentation as code
- CI/CD para data pipelines

## 🔄 CI/CD Pipeline

```yaml
# .github/workflows/dbt.yml
name: dbt CI/CD
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: dbt test
        run: |
          dbt deps
          dbt run --select state:modified+
          dbt test --select state:modified+
```

## 📈 Roadmap

- [ ] Implementar Machine Learning para previsão de preços
- [ ] Adicionar alertas via Slack/Email
- [ ] API para consumo de métricas
- [ ] Expansion para crypto DeFi analytics
- [ ] Real-time streaming com Kafka

## 🤝 Contribuindo

Este é um projeto de portfólio, mas sugestões são bem-vindas! Abra uma issue ou PR.

## 📝 Licença

MIT License - Sinta-se livre para usar este projeto como referência.

## 📧 Contato

[Seu Nome] - [seu@email.com]
Portfolio: [seu-portfolio.com]
LinkedIn: [linkedin.com/in/seu-perfil]

---

**⭐ Se este projeto foi útil, considere dar uma estrela no GitHub!**
