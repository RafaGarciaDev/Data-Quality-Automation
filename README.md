# 🎯 DataGuard - Automated Data Quality Platform

> Enterprise-grade data quality automation framework with real-time monitoring and anomaly detection

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Great Expectations](https://img.shields.io/badge/Great_Expectations-0.18+-orange.svg)
![dbt](https://img.shields.io/badge/dbt-1.7+-green.svg)
![Apache Airflow](https://img.shields.io/badge/Airflow-2.8+-red.svg)

## 🎯 Visão Geral

**DataGuard** é uma plataforma completa de automação de qualidade de dados que implementa validações em múltiplas camadas, detecção de anomalias, monitoramento contínuo e alertas proativos.

### Problema Resolvido

Em ambientes de dados modernos, garantir qualidade é crítico mas desafiador:
- ❌ Dados ruins custam às empresas milhões
- ❌ Validações manuais não escalam
- ❌ Problemas descobertos tarde demais
- ❌ Falta de visibilidade sobre saúde dos dados

### Nossa Solução

✅ **Validações Automatizadas**: 100+ regras pré-configuradas
✅ **Detecção de Anomalias**: ML-powered anomaly detection
✅ **Monitoramento Contínuo**: Real-time data profiling
✅ **Alertas Inteligentes**: Slack/Email/PagerDuty integration
✅ **Data Observability**: Linhagem, impacto e SLA tracking

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES                                  │
│  Databases • Data Warehouses • Data Lakes • APIs • Streaming        │
└────────────────────────┬────────────────────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │   Data Quality Framework      │
         └───────────────┬───────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼────────┐ ┌────▼──────┐ ┌──────▼────────┐
│  Validation    │ │ Profiling │ │   Anomaly     │
│    Engine      │ │  Engine   │ │  Detection    │
│                │ │           │ │               │
│ • Schema       │ │ • Stats   │ │ • ML Models   │
│ • Business     │ │ • Nulls   │ │ • Thresholds  │
│ • Referential  │ │ • Uniques │ │ • Patterns    │
└───────┬────────┘ └────┬──────┘ └──────┬────────┘
        │                │                │
        └────────────────┼────────────────┘
                         │
        ┌────────────────▼────────────────┐
        │      Results Aggregator         │
        └────────────────┬────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼────────┐ ┌────▼──────┐ ┌──────▼────────┐
│  Metadata DB   │ │ Dashboards│ │   Alerting    │
│  (PostgreSQL)  │ │ (Superset)│ │ (Slack/Email) │
└────────────────┘ └───────────┘ └───────────────┘
```

## 🛠️ Tech Stack

### Core Framework
- **Great Expectations**: Validações e profiling
- **dbt**: Transformações com testes integrados
- **Soda Core**: SQL-based data quality checks
- **Apache Airflow**: Orquestração e scheduling

### Data Quality Components
- **Pandera**: DataFrame validation
- **schema**: Python schema validation
- **pydantic**: Data models validation
- **cerberus**: Lightweight validation

### Anomaly Detection
- **Prophet**: Time series forecasting
- **scikit-learn**: Isolation Forest, One-Class SVM
- **statsmodels**: Statistical anomaly detection
- **PyOD**: Outlier detection algorithms

### Monitoring & Observability
- **Prometheus**: Metrics collection
- **Grafana**: Visualization dashboards
- **Apache Superset**: BI dashboards
- **ELK Stack**: Logging and analysis

### Storage & Compute
- **PostgreSQL**: Metadata storage
- **Redis**: Caching and queuing
- **Apache Spark**: Large-scale processing
- **DuckDB**: Embedded analytics

## 📁 Estrutura do Projeto

```
data-quality-platform/
├── README.md
├── docker-compose.yml
├── requirements.txt
│
├── framework/                          # Core framework
│   ├── __init__.py
│   ├── validators/                     # Validation engines
│   │   ├── schema_validator.py         # Schema validation
│   │   ├── business_validator.py       # Business rules
│   │   ├── referential_validator.py    # Referential integrity
│   │   ├── custom_validator.py         # Custom validators
│   │   └── ml_validator.py             # ML-based validation
│   │
│   ├── profilers/                      # Data profiling
│   │   ├── statistical_profiler.py     # Stats profiling
│   │   ├── quality_profiler.py         # Quality metrics
│   │   └── drift_detector.py           # Schema/data drift
│   │
│   ├── anomaly/                        # Anomaly detection
│   │   ├── statistical_detector.py     # Z-score, IQR
│   │   ├── ml_detector.py              # Isolation Forest, etc
│   │   └── time_series_detector.py     # Prophet-based
│   │
│   ├── orchestration/                  # Workflow management
│   │   ├── airflow_dags/               # Airflow DAGs
│   │   └── schedulers/                 # Custom schedulers
│   │
│   ├── alerts/                         # Alerting system
│   │   ├── slack_notifier.py
│   │   ├── email_notifier.py
│   │   └── pagerduty_notifier.py
│   │
│   └── utils/                          # Utilities
│       ├── config.py
│       ├── database.py
│       └── logger.py
│
├── pipelines/                          # DQ pipelines
│   ├── batch/                          # Batch validation
│   │   ├── daily_quality_checks.py
│   │   ├── weekly_profiling.py
│   │   └── monthly_reconciliation.py
│   │
│   ├── streaming/                      # Stream validation
│   │   ├── kafka_validator.py
│   │   └── real_time_checks.py
│   │
│   └── dbt_tests/                      # dbt test suite
│       ├── generic/                    # Generic tests
│       ├── singular/                   # Singular tests
│       └── macros/                     # Custom macros
│
├── tests/                              # Test suites
│   ├── unit/                           # Unit tests
│   ├── integration/                    # Integration tests
│   └── expectations/                   # Great Expectations
│       ├── suites/                     # Expectation suites
│       └── checkpoints/                # Validation checkpoints
│
├── dashboards/                         # Monitoring dashboards
│   ├── grafana/                        # Grafana dashboards
│   ├── superset/                       # Superset dashboards
│   └── notebooks/                      # Jupyter analysis
│
├── config/                             # Configuration
│   ├── data_sources.yaml               # Data source configs
│   ├── validation_rules.yaml           # Validation rules
│   ├── alert_rules.yaml                # Alert configurations
│   └── sla_definitions.yaml            # SLA definitions
│
├── docs/                               # Documentation
│   ├── architecture.md
│   ├── validation_catalog.md           # Catalog of validations
│   ├── alert_runbook.md                # Alert response guide
│   └── api_reference.md
│
└── examples/                           # Example implementations
    ├── ecommerce_dq.py                 # E-commerce use case
    ├── financial_dq.py                 # Financial use case
    └── healthcare_dq.py                # Healthcare use case
```

## 🚀 Quick Start

### Prerequisites
```bash
# Required
Python 3.11+
Docker & Docker Compose
PostgreSQL 14+

# Optional but recommended
Apache Spark 3.4+
Apache Airflow 2.8+
```

### Installation

```bash
# Clone repository
git clone https://github.com/seu-usuario/data-quality-platform.git
cd data-quality-platform

# Setup with Docker (recommended)
docker-compose up -d

# Or local installation
pip install -r requirements.txt

# Initialize Great Expectations
great_expectations init

# Setup database
python scripts/init_db.py

# Run sample validation
python examples/financial_dq.py
```

### Quick Example

```python
from framework.validators import SchemaValidator, BusinessValidator
from framework.profilers import QualityProfiler
from framework.anomaly import MLDetector

# 1. Schema Validation
schema_validator = SchemaValidator()
schema_results = schema_validator.validate(
    df=sales_data,
    schema={
        'transaction_id': 'string',
        'amount': 'float',
        'date': 'datetime'
    }
)

# 2. Business Rules
business_validator = BusinessValidator()
business_results = business_validator.validate(
    df=sales_data,
    rules=[
        {'column': 'amount', 'min': 0, 'max': 1000000},
        {'column': 'date', 'not_future': True},
        {'column': 'customer_id', 'exists_in': customers_df}
    ]
)

# 3. Data Profiling
profiler = QualityProfiler()
profile = profiler.profile(sales_data)
print(f"Completeness: {profile.completeness}%")
print(f"Uniqueness: {profile.uniqueness}%")
print(f"Validity: {profile.validity}%")

# 4. Anomaly Detection
detector = MLDetector(method='isolation_forest')
anomalies = detector.detect(sales_data['amount'])
print(f"Found {len(anomalies)} anomalies")

# 5. Generate Report
from framework.reports import QualityReport
report = QualityReport(
    schema_results=schema_results,
    business_results=business_results,
    profile=profile,
    anomalies=anomalies
)
report.save('reports/sales_quality_report.html')
```

## 📊 Features Principais

### 1. Multi-Layer Validation

#### Schema Validation
```python
# Automatic schema detection and validation
- Data types validation
- Column presence/absence
- Naming conventions
- Schema evolution tracking
```

#### Business Rules Validation
```python
# Custom business logic
- Range checks (min/max)
- Referential integrity
- Cross-field validation
- Temporal consistency
- Domain-specific rules
```

#### Statistical Validation
```python
# Statistical properties
- Null percentage thresholds
- Uniqueness requirements
- Distribution checks
- Cardinality constraints
- Value frequency analysis
```

### 2. Data Profiling

```python
# Comprehensive data profiling
profile = {
    'completeness': 98.5,      # % non-null
    'uniqueness': 100.0,        # % unique values
    'validity': 99.2,           # % valid values
    'consistency': 97.8,        # Cross-table consistency
    'timeliness': 'on_time',    # SLA compliance
    'accuracy': 99.5,           # vs golden source
}
```

### 3. Anomaly Detection

#### Statistical Methods
- Z-score detection
- IQR (Interquartile Range)
- Grubbs' test
- DBSCAN clustering

#### ML Methods
- Isolation Forest
- One-Class SVM
- Local Outlier Factor (LOF)
- Autoencoders

#### Time Series
- Prophet forecasting
- ARIMA models
- Seasonal decomposition
- Trend analysis

### 4. Real-time Monitoring

```python
# Dashboard metrics
{
    'total_validations': 1250,
    'success_rate': 98.4,
    'failed_validations': 20,
    'anomalies_detected': 15,
    'avg_processing_time': '2.3s',
    'data_freshness': '5 minutes ago'
}
```

### 5. Intelligent Alerting

```yaml
alert_rules:
  - name: "High Null Rate"
    condition: "null_percentage > 5%"
    severity: "high"
    channels: ["slack", "email"]
    
  - name: "Schema Drift"
    condition: "new_column_detected"
    severity: "critical"
    channels: ["slack", "pagerduty"]
    
  - name: "Anomaly Spike"
    condition: "anomaly_count > 100"
    severity: "medium"
    channels: ["slack"]
```

## 📈 Use Cases Implementados

### 1. E-commerce Data Quality

```python
# Validations for e-commerce data
- Product catalog integrity
- Price consistency
- Inventory reconciliation
- Order validation
- Customer data quality
```

### 2. Financial Data Quality

```python
# Financial compliance validations
- Transaction integrity
- Balance reconciliation
- Regulatory compliance (SOX)
- Fraud detection patterns
- Audit trail completeness
```

### 3. Healthcare Data Quality

```python
# Healthcare-specific validations
- HIPAA compliance checks
- Patient record integrity
- Clinical data validation
- Billing accuracy
- Lab result consistency
```

## 🧪 Validation Examples

### Example 1: Customer Data Validation

```python
from framework.validators import DataQualityValidator

validator = DataQualityValidator()

# Define expectations
validator.expect_column_values_to_not_be_null('customer_id')
validator.expect_column_values_to_be_unique('email')
validator.expect_column_values_to_match_regex('phone', r'^\d{10}$')
validator.expect_column_values_to_be_in_set('status', ['active', 'inactive'])
validator.expect_column_mean_to_be_between('age', 18, 100)

# Run validation
results = validator.validate(customers_df)

# Check results
if results.success:
    print("All validations passed!")
else:
    print(f"Failed: {results.failed_count} validations")
    for failure in results.failures:
        print(f"  - {failure.expectation}: {failure.message}")
```

### Example 2: Transaction Anomaly Detection

```python
from framework.anomaly import TimeSeriesDetector
import pandas as pd

# Load transaction data
transactions = pd.read_sql("SELECT date, amount FROM transactions", conn)

# Initialize detector
detector = TimeSeriesDetector(
    method='prophet',
    sensitivity=0.95,
    seasonality='daily'
)

# Detect anomalies
anomalies = detector.detect(
    data=transactions,
    timestamp_col='date',
    value_col='amount'
)

# Alert if anomalies found
if len(anomalies) > 0:
    alert_manager.send_alert(
        title="Transaction Anomalies Detected",
        message=f"Found {len(anomalies)} anomalous transactions",
        severity="high",
        data=anomalies
    )
```

### Example 3: Data Profiling & Drift Detection

```python
from framework.profilers import DriftDetector

# Initialize drift detector
drift_detector = DriftDetector()

# Profile current data
current_profile = drift_detector.profile(current_data)

# Compare with baseline
drift_report = drift_detector.detect_drift(
    baseline_profile=baseline_profile,
    current_profile=current_profile,
    threshold=0.1  # 10% change threshold
)

# Check for significant drift
if drift_report.has_drift:
    print("Schema/Data Drift Detected:")
    for change in drift_report.changes:
        print(f"  - {change.column}: {change.metric} changed by {change.delta}%")
```

## 🔧 Configuration

### Data Source Configuration

```yaml
# config/data_sources.yaml
data_sources:
  postgres_prod:
    type: postgresql
    host: prod-db.company.com
    port: 5432
    database: production
    schema: public
    
  snowflake_warehouse:
    type: snowflake
    account: company.snowflakecomputing.com
    warehouse: ANALYTICS_WH
    database: ANALYTICS_DB
    
  s3_data_lake:
    type: s3
    bucket: company-data-lake
    prefix: raw/
```

### Validation Rules

```yaml
# config/validation_rules.yaml
validation_suites:
  customer_data:
    - name: "Email Format"
      type: regex
      column: email
      pattern: "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
      
    - name: "Age Range"
      type: range
      column: age
      min: 0
      max: 120
      
    - name: "Required Fields"
      type: not_null
      columns: [customer_id, email, created_at]
```

## 📊 Monitoring & Dashboards

### Grafana Dashboard Metrics

```
┌─────────────────────────────────────────────────┐
│  Data Quality Score: 98.5%  ↑ 0.5%              │
│  Validations Today: 1,250   ✓ 1,230  ✗ 20      │
│  Anomalies Detected: 15     ⚠ 8  🔴 7           │
│  Data Freshness: 5 min ago  ✓ On Track         │
└─────────────────────────────────────────────────┘

│  Validation Success Rate (Last 7 Days)          │
│  ████████████████████████████████████  98.4%    │
│                                                  │
│  Top Failing Validations                        │
│  1. customer.age range check      - 8 failures  │
│  2. orders.amount > 0            - 5 failures  │
│  3. products.price not null      - 4 failures  │
└─────────────────────────────────────────────────┘
```

## 🎓 Best Practices Demonstrated

✅ **Separation of Concerns**: Validators, profilers, detectors are independent
✅ **Configuration as Code**: YAML-based rule definitions
✅ **Observability**: Comprehensive logging and metrics
✅ **Scalability**: Spark integration for big data
✅ **Maintainability**: Modular design, extensive documentation
✅ **CI/CD Integration**: Automated testing in pipelines
✅ **Data Lineage**: Track data quality across transformations
✅ **SLA Management**: Track and alert on SLA breaches

## 🚀 Advanced Features

### 1. Data Quality Score

```python
# Composite quality score calculation
quality_score = (
    0.3 * completeness +
    0.2 * validity +
    0.2 * consistency +
    0.15 * timeliness +
    0.15 * accuracy
)
```

### 2. Automated Remediation

```python
# Automatic data fixing (when safe)
if validation.failed and validation.is_fixable:
    fixed_data = auto_fixer.fix(data, validation.fix_strategy)
    validator.re_validate(fixed_data)
```

### 3. Data Quality SLAs

```yaml
slas:
  critical_tables:
    freshness: "< 15 minutes"
    completeness: "> 99%"
    validity: "> 99.5%"
    
  analytics_tables:
    freshness: "< 1 hour"
    completeness: "> 95%"
    validity: "> 98%"
```

## 📚 Documentation

- [Architecture Guide](docs/architecture.md)
- [Validation Catalog](docs/validation_catalog.md) - 100+ pre-built validations
- [Alert Runbook](docs/alert_runbook.md) - How to respond to alerts
- [API Reference](docs/api_reference.md) - Complete API docs
- [Custom Validator Guide](docs/custom_validators.md)

## 🤝 Contributing

Contributions welcome! See [CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 License

MIT License

## 👤 Author

**[Seu Nome]**
- Portfolio: [seu-portfolio.com]
- LinkedIn: [linkedin.com/in/seu-perfil]
- Email: [seu@email.com]

---

**⭐ Se este projeto foi útil, considere dar uma estrela!**
