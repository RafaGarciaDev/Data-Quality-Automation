# 🤖 AutoFlow - Enterprise Process Automation Platform

> Full-stack automation platform combining RPA, workflow orchestration, and business process automation

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![React](https://img.shields.io/badge/React-18+-61DAFB.svg)
![Prefect](https://img.shields.io/badge/Prefect-2.14+-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Visão Geral

**AutoFlow** é uma plataforma moderna de automação de processos empresariais que unifica:

- **🤖 RPA (Robotic Process Automation)**: Automação de tarefas repetitivas, web scraping, preenchimento de formulários
- **⚙️ Workflow Orchestration**: Orquestração de processos complexos com Prefect
- **📋 BPM (Business Process Management)**: Gestão de aprovações, notificações e integrações
- **📊 Monitoring & Analytics**: Dashboards em tempo real, logs, métricas de performance

### Casos de Uso Implementados (Financeiro)

1. **Automação de Reconciliação Bancária**
   - Download automático de extratos
   - Matching de transações
   - Identificação de discrepâncias
   - Geração de relatórios

2. **Processamento de Faturas (Invoice Processing)**
   - OCR de documentos PDF
   - Extração de dados estruturados
   - Validação contra regras de negócio
   - Workflow de aprovação

3. **Geração Automatizada de Relatórios Financeiros**
   - Consolidação de dados multi-fonte
   - Cálculos de KPIs
   - Distribuição automática por email
   - Agendamento flexível

4. **Monitoramento de Compliance**
   - Verificação de limites de transações
   - Alertas de anomalias
   - Auditoria automatizada

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                               │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐  │
│  │  React Dashboard │  │  Workflow Builder │  │  Bot Designer    │  │
│  │  (Monitoring)    │  │  (Visual Editor)  │  │  (RPA Config)    │  │
│  └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘  │
└───────────┼──────────────────────┼──────────────────────┼───────────┘
            │                      │                      │
            └──────────────────────┼──────────────────────┘
                                   │
                         ┌─────────▼─────────┐
                         │   API Gateway     │
                         │   (FastAPI)       │
                         └─────────┬─────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
┌───────▼────────┐    ┌───────────▼──────────┐    ┌─────────▼────────┐
│ Workflow Engine│    │   RPA Engine         │    │  Integration Hub │
│   (Prefect)    │    │   (Selenium/         │    │  (API Connectors)│
│                │    │    Playwright)       │    │                  │
│ • Scheduling   │    │ • Web Automation     │    │ • Email (SMTP)   │
│ • Retry Logic  │    │ • OCR (Tesseract)    │    │ • Slack          │
│ • Parallel Exec│    │ • PDF Processing     │    │ • Webhooks       │
│ • Event-driven │    │ • Form Filling       │    │ • REST APIs      │
└───────┬────────┘    └───────────┬──────────┘    └─────────┬────────┘
        │                         │                          │
        └─────────────────────────┼──────────────────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │     Data Layer             │
                    │                            │
                    │  ┌──────────┐  ┌────────┐ │
                    │  │PostgreSQL│  │  Redis │ │
                    │  │(Metadata)│  │(Queue) │ │
                    │  └──────────┘  └────────┘ │
                    │                            │
                    │  ┌──────────┐  ┌────────┐ │
                    │  │  MinIO   │  │MongoDB │ │
                    │  │(Files)   │  │(Logs)  │ │
                    │  └──────────┘  └────────┘ │
                    └────────────────────────────┘
```

## 🛠️ Tech Stack

### Backend
- **API Framework**: FastAPI (async, high-performance)
- **Workflow Engine**: Prefect 2.x (modern orchestration)
- **RPA Tools**: 
  - Selenium/Playwright (web automation)
  - PyPDF2/pdfplumber (PDF processing)
  - Tesseract OCR (document extraction)
  - Beautiful Soup (web scraping)
- **Task Queue**: Celery + Redis
- **Database**: PostgreSQL (relational), MongoDB (logs)
- **Storage**: MinIO (S3-compatible object storage)

### Frontend
- **Framework**: React 18 + TypeScript
- **UI Library**: Material-UI / Ant Design
- **State Management**: Redux Toolkit
- **Workflow Visualization**: React Flow
- **Charts**: Recharts / Apache ECharts

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Orchestration**: Kubernetes (opcional)
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus + Grafana
- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana)

## 📁 Estrutura do Projeto

```
automation-platform/
├── README.md
├── docker-compose.yml
├── .env.example
│
├── backend/                          # API e serviços Python
│   ├── app/
│   │   ├── main.py                   # FastAPI application
│   │   ├── api/                      # API endpoints
│   │   │   ├── workflows.py
│   │   │   ├── bots.py
│   │   │   ├── executions.py
│   │   │   └── integrations.py
│   │   ├── core/                     # Core functionality
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/                   # Data models
│   │   ├── schemas/                  # Pydantic schemas
│   │   └── services/                 # Business logic
│   ├── requirements.txt
│   └── Dockerfile
│
├── workflows/                        # Prefect workflows
│   ├── financial/
│   │   ├── bank_reconciliation.py
│   │   ├── invoice_processing.py
│   │   ├── report_generation.py
│   │   └── compliance_monitoring.py
│   ├── common/
│   │   ├── base_workflow.py
│   │   └── utilities.py
│   └── deployment.py
│
├── bots/                             # RPA bots
│   ├── scrapers/
│   │   ├── bank_statement_bot.py
│   │   ├── invoice_download_bot.py
│   │   └── web_scraper_base.py
│   ├── processors/
│   │   ├── pdf_extractor.py
│   │   ├── ocr_processor.py
│   │   └── data_validator.py
│   └── config/
│       └── bot_configs.yaml
│
├── frontend/                         # React application
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard/
│   │   │   ├── WorkflowBuilder/
│   │   │   ├── BotDesigner/
│   │   │   └── Monitoring/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── store/
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
│
├── infrastructure/                   # Infrastructure as Code
│   ├── docker/
│   ├── kubernetes/
│   └── terraform/
│
├── docs/                            # Documentation
│   ├── architecture.md
│   ├── api-reference.md
│   ├── workflow-guide.md
│   ├── bot-development.md
│   └── deployment-guide.md
│
└── examples/                        # Example implementations
    ├── simple_workflow.py
    ├── custom_bot.py
    └── integration_example.py
```

## 🚀 Quick Start

### Pré-requisitos

- Docker & Docker Compose
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 7+

### 1. Clone e Setup

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/automation-platform.git
cd automation-platform

# Copiar variáveis de ambiente
cp .env.example .env
# Editar .env com suas configurações
```

### 2. Setup com Docker (Recomendado)

```bash
# Subir todos os serviços
docker-compose up -d

# Verificar status
docker-compose ps

# Acessar aplicação
# Frontend: http://localhost:3000
# API: http://localhost:8000
# Prefect UI: http://localhost:4200
# Grafana: http://localhost:3001
```

### 3. Setup Local (Desenvolvimento)

**Backend:**
```bash
cd backend

# Criar virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
.\venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Rodar migrations
alembic upgrade head

# Iniciar servidor
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend

# Instalar dependências
npm install

# Iniciar dev server
npm run dev
```

**Workflows (Prefect):**
```bash
cd workflows

# Iniciar Prefect server
prefect server start

# Em outro terminal, fazer deploy dos workflows
python deployment.py
```

## 📊 Casos de Uso Detalhados

### 1. Reconciliação Bancária Automatizada

```python
# workflows/financial/bank_reconciliation.py
from prefect import flow, task
from datetime import datetime

@task
def download_bank_statement(bank_name: str, date: datetime):
    """Download statement via RPA bot"""
    # Bot automation code
    pass

@task
def extract_transactions(statement_file: str):
    """Extract transactions using OCR"""
    # PDF processing + OCR
    pass

@task
def match_with_erp(transactions: list):
    """Match with ERP system"""
    # Matching logic
    pass

@task
def generate_reconciliation_report(matched, unmatched):
    """Generate final report"""
    # Report generation
    pass

@flow(name="Bank Reconciliation")
def bank_reconciliation_flow(bank: str, date: datetime):
    statement = download_bank_statement(bank, date)
    transactions = extract_transactions(statement)
    matched, unmatched = match_with_erp(transactions)
    report = generate_reconciliation_report(matched, unmatched)
    return report
```

### 2. Processamento de Faturas com OCR

```python
# workflows/financial/invoice_processing.py
from prefect import flow, task
from typing import Dict

@task
def detect_invoice_arrival():
    """Monitor email for new invoices"""
    pass

@task
def extract_invoice_data(pdf_path: str) -> Dict:
    """Extract structured data from invoice PDF"""
    # OCR + data extraction
    pass

@task
def validate_invoice(invoice_data: Dict) -> bool:
    """Validate against business rules"""
    # Validation logic
    pass

@task
def request_approval(invoice_data: Dict):
    """Send for approval via email/Slack"""
    pass

@task
def update_erp_system(invoice_data: Dict):
    """Update ERP with approved invoice"""
    pass

@flow(name="Invoice Processing")
def invoice_processing_flow():
    invoices = detect_invoice_arrival()
    for invoice_file in invoices:
        data = extract_invoice_data(invoice_file)
        if validate_invoice(data):
            request_approval(data)
            # Approval webhook will trigger next step
```

## 🎨 Features Principais

### Workflow Builder Visual
- Drag-and-drop interface
- Pre-built templates
- Custom node creation
- Real-time validation

### RPA Bot Designer
- No-code bot configuration
- Selector recording
- Screenshot validation
- Error handling rules

### Monitoring Dashboard
- Real-time execution status
- Performance metrics
- Error tracking
- Resource utilization

### Integration Hub
- 20+ pre-built connectors
- REST API integration
- Webhook support
- Custom connector SDK

## 🔒 Segurança

- **Authentication**: JWT tokens + OAuth2
- **Authorization**: RBAC (Role-Based Access Control)
- **Encryption**: TLS/SSL para todas as comunicações
- **Secrets Management**: Vault integration
- **Audit Log**: Todas as ações são registradas
- **API Rate Limiting**: Proteção contra abuse

## 📈 Monitoramento e Observabilidade

### Métricas Coletadas
- Workflow execution time
- Success/failure rates
- Resource consumption
- Bot performance
- API latency

### Alertas
- Workflow failures
- SLA breaches
- Resource thresholds
- Anomaly detection

## 🧪 Testes

```bash
# Backend tests
cd backend
pytest tests/ -v --cov=app

# Frontend tests
cd frontend
npm run test

# Integration tests
docker-compose -f docker-compose.test.yml up
pytest integration_tests/

# Load tests
locust -f load_tests/locustfile.py
```

## 📚 Documentação

- **[Architecture Overview](docs/architecture.md)**: Design decisions e padrões
- **[API Reference](docs/api-reference.md)**: OpenAPI/Swagger docs
- **[Workflow Guide](docs/workflow-guide.md)**: Como criar workflows
- **[Bot Development](docs/bot-development.md)**: Desenvolver RPA bots
- **[Deployment Guide](docs/deployment-guide.md)**: Deploy em produção

## 🎓 Conceitos Demonstrados

Este projeto demonstra expertise em:

✅ **Arquitetura de Software**
- Microservices architecture
- Event-driven design
- Clean Architecture principles
- SOLID principles

✅ **Backend Development**
- REST API design
- Async programming (asyncio)
- ORM (SQLAlchemy)
- Task queues (Celery)

✅ **Frontend Development**
- Modern React patterns
- State management
- Responsive design
- Real-time updates (WebSockets)

✅ **DevOps & Infrastructure**
- Containerization
- CI/CD pipelines
- Infrastructure as Code
- Monitoring & logging

✅ **RPA & Automation**
- Web scraping
- Document processing (OCR)
- Workflow orchestration
- Integration patterns

✅ **Data Engineering**
- ETL pipelines
- Data validation
- Schema management
- Data lineage

## 🚀 Roadmap

- [x] Core API implementation
- [x] Prefect workflow engine
- [x] Basic RPA bots
- [x] Frontend dashboard
- [ ] AI-powered automation suggestions
- [ ] Advanced analytics
- [ ] Mobile app
- [ ] Marketplace for workflows/bots
- [ ] Enterprise SSO integration
- [ ] Multi-tenancy support

## 🤝 Contribuindo

Este é um projeto de portfólio, mas contribuições são bem-vindas!

1. Fork o projeto
2. Crie uma feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes

## 👤 Autor

**[Seu Nome]**
- Portfolio: [seu-portfolio.com]
- LinkedIn: [linkedin.com/in/seu-perfil]
- Email: [seu@email.com]

## 🙏 Agradecimentos

- Prefect team pela excelente ferramenta de orquestração
- FastAPI pela framework incrível
- Comunidade open-source

---

**⭐ Se este projeto foi útil, considere dar uma estrela!**

## 📸 Screenshots

### Dashboard
![Dashboard](docs/images/dashboard.png)

### Workflow Builder
![Workflow Builder](docs/images/workflow-builder.png)

### Monitoring
![Monitoring](docs/images/monitoring.png)
