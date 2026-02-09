# 🚀 AutoFlow - Setup Guide

Complete guide to setting up and running the AutoFlow automation platform.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start with Docker](#quick-start-with-docker)
3. [Local Development Setup](#local-development-setup)
4. [Configuration](#configuration)
5. [Running Workflows](#running-workflows)
6. [Creating Custom Bots](#creating-custom-bots)
7. [Monitoring and Troubleshooting](#monitoring-and-troubleshooting)
8. [Production Deployment](#production-deployment)

---

## Prerequisites

### Required Software

- **Docker** (v20.10+) and **Docker Compose** (v2.0+)
- **Python** 3.11+
- **Node.js** 18+ and npm
- **PostgreSQL** 14+
- **Redis** 7+

### Optional but Recommended

- **Git** for version control
- **Make** for running commands
- **VS Code** or **PyCharm** for development

### System Requirements

- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: 20GB free space
- **OS**: Linux, macOS, or Windows (with WSL2)

---

## Quick Start with Docker

The fastest way to get AutoFlow running is using Docker Compose.

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/automation-platform.git
cd automation-platform
```

### 2. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
nano .env  # or use your preferred editor
```

**Important variables to set:**
- `SECRET_KEY`: Generate with `openssl rand -hex 32`
- `JWT_SECRET_KEY`: Generate with `openssl rand -hex 32`
- `POSTGRES_PASSWORD`: Set a strong password
- Email and Slack credentials (if using notifications)

### 3. Start All Services

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/docs
- **Prefect UI**: http://localhost:4200
- **Grafana**: http://localhost:3001 (admin/admin)

### 5. Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Create admin user
docker-compose exec backend python scripts/create_admin.py
```

### 6. Run Sample Workflow

```bash
# Deploy workflows to Prefect
docker-compose exec prefect-agent python /workflows/deployment.py

# Trigger bank reconciliation workflow
docker-compose exec prefect-agent python -c "
from workflows.financial.bank_reconciliation import bank_reconciliation_flow
import asyncio
asyncio.run(bank_reconciliation_flow())
"
```

---

## Local Development Setup

For active development, you may prefer running services locally.

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-asyncio pytest-cov black flake8 mypy

# Setup pre-commit hooks (optional)
pip install pre-commit
pre-commit install

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Development Features:**
- Auto-reload on code changes
- Interactive API docs at `/api/docs`
- Enhanced error messages
- Debug logging

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

### Prefect Setup

```bash
cd workflows

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install Prefect
pip install -r requirements.txt

# Start Prefect server (in one terminal)
prefect server start

# Start Prefect agent (in another terminal)
prefect agent start -q default

# Deploy workflows
python deployment.py
```

---

## Configuration

### Environment Variables

#### Core Settings

```bash
# Application
ENVIRONMENT=development  # development, staging, production
DEBUG=true
SECRET_KEY=your-secret-key-min-32-chars
PROJECT_NAME=AutoFlow
```

#### Database Configuration

```bash
# PostgreSQL
DATABASE_URL=postgresql://autoflow:autoflow123@localhost:5432/autoflow

# Redis
REDIS_URL=redis://localhost:6379

# MongoDB (for logs)
MONGODB_URL=mongodb://autoflow:autoflow123@localhost:27017
```

#### RPA Bot Configuration

```bash
# Chrome settings
CHROME_DRIVER_PATH=/usr/local/bin/chromedriver
HEADLESS_BROWSER=true
SCREENSHOT_ON_ERROR=true
DEFAULT_TIMEOUT=30

# OCR settings
TESSERACT_PATH=/usr/bin/tesseract
OCR_LANGUAGE=eng+por
```

#### Notifications

```bash
# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=noreply@autoflow.com

# Slack
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL
SLACK_BOT_TOKEN=xoxb-your-bot-token
```

### Database Initialization

Create necessary database schemas:

```bash
# Create databases
createdb autoflow
createdb prefect

# Run migrations
alembic upgrade head

# Seed initial data (optional)
python scripts/seed_data.py
```

---

## Running Workflows

### Via Prefect UI

1. Open Prefect UI at http://localhost:4200
2. Navigate to "Deployments"
3. Find your workflow (e.g., "Bank Reconciliation")
4. Click "Quick Run" or "Custom Run" to set parameters

### Via Python Code

```python
from workflows.financial.bank_reconciliation import bank_reconciliation_flow
from datetime import datetime
import asyncio

async def main():
    result = await bank_reconciliation_flow(
        bank_name="Bank of America",
        reconciliation_date=datetime.now()
    )
    print(f"Result: {result}")

asyncio.run(main())
```

### Via API

```bash
# Trigger workflow via API
curl -X POST http://localhost:8000/api/v1/workflows/execute \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "workflow_name": "bank_reconciliation",
    "parameters": {
      "bank_name": "Bank of America"
    }
  }'
```

### Via CLI

```bash
# Using Prefect CLI
prefect deployment run "Bank Reconciliation/production"

# With parameters
prefect deployment run "Bank Reconciliation/production" \
  --param bank_name="Chase" \
  --param reconciliation_date="2024-01-15"
```

---

## Creating Custom Bots

### 1. Create Bot Class

```python
# bots/custom/my_custom_bot.py

from selenium import webdriver
from selenium.webdriver.common.by import By
import logging

logger = logging.getLogger(__name__)

class MyCustomBot:
    def __init__(self):
        self.driver = None
    
    def setup_driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        self.driver = webdriver.Chrome(options=options)
    
    def execute(self):
        try:
            self.setup_driver()
            
            # Your automation logic here
            self.driver.get("https://example.com")
            
            # Do something
            element = self.driver.find_element(By.ID, "my-element")
            data = element.text
            
            logger.info(f"Extracted: {data}")
            return data
            
        finally:
            if self.driver:
                self.driver.quit()
```

### 2. Create Workflow

```python
# workflows/custom/my_workflow.py

from prefect import flow, task
from bots.custom.my_custom_bot import MyCustomBot

@task
def run_bot():
    bot = MyCustomBot()
    return bot.execute()

@task
def process_data(data):
    # Process the data
    return processed_data

@flow(name="My Custom Workflow")
def my_custom_workflow():
    data = run_bot()
    result = process_data(data)
    return result
```

### 3. Deploy Workflow

```python
# workflows/deploy_custom.py

from prefect.deployments import Deployment
from my_workflow import my_custom_workflow

deployment = Deployment.build_from_flow(
    flow=my_custom_workflow,
    name="production",
    work_queue_name="default",
    schedules=[
        # Run daily at 9 AM
        {"cron": "0 9 * * *", "timezone": "America/New_York"}
    ]
)

if __name__ == "__main__":
    deployment.apply()
```

---

## Monitoring and Troubleshooting

### Viewing Logs

```bash
# Docker logs
docker-compose logs -f backend
docker-compose logs -f prefect-agent
docker-compose logs -f celery-worker

# Application logs
tail -f backend/logs/app.log

# Workflow logs
# Check Prefect UI for flow run logs
```

### Health Checks

```bash
# Check API health
curl http://localhost:8000/health

# Check database connection
docker-compose exec backend python -c "
from app.core.database import engine
import asyncio
async def check():
    async with engine.begin() as conn:
        print('Database connected!')
asyncio.run(check())
"

# Check Redis
docker-compose exec redis redis-cli ping
```

### Common Issues

#### Issue: Bot fails with "chromedriver not found"

**Solution:**
```bash
# Install chromedriver
wget https://chromedriver.storage.googleapis.com/LATEST_RELEASE
LATEST=$(cat LATEST_RELEASE)
wget https://chromedriver.storage.googleapis.com/$LATEST/chromedriver_linux64.zip
unzip chromedriver_linux64.zip
sudo mv chromedriver /usr/local/bin/
sudo chmod +x /usr/local/bin/chromedriver
```

#### Issue: OCR not working

**Solution:**
```bash
# Install Tesseract
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-por

# Verify installation
tesseract --version
```

#### Issue: Database connection refused

**Solution:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Restart if needed
docker-compose restart postgres

# Check connection
psql -h localhost -U autoflow -d autoflow
```

---

## Production Deployment

### Security Checklist

- [ ] Change all default passwords
- [ ] Use strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Enable HTTPS with SSL certificates
- [ ] Set up firewall rules
- [ ] Enable audit logging
- [ ] Implement rate limiting
- [ ] Set up backup strategy
- [ ] Configure monitoring alerts

### Deploy with Docker

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Enable Nginx reverse proxy
docker-compose --profile production up -d nginx
```

### Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace autoflow

# Apply configurations
kubectl apply -f infrastructure/kubernetes/

# Check deployment
kubectl get pods -n autoflow
kubectl get services -n autoflow
```

### Monitoring Setup

```bash
# Prometheus metrics available at
http://localhost:9090

# Grafana dashboards at
http://localhost:3001

# Import pre-built dashboards from
infrastructure/docker/grafana/dashboards/
```

---

## Next Steps

1. **Explore Examples**: Check `/examples` directory for sample implementations
2. **Read Documentation**: Full docs at `/docs`
3. **Join Community**: GitHub Discussions
4. **Contribute**: Pull requests welcome!

## Support

- 📧 Email: support@autoflow.com
- 💬 Slack: [AutoFlow Community](https://slack.autoflow.com)
- 🐛 Issues: [GitHub Issues](https://github.com/your-username/automation-platform/issues)
- 📖 Docs: [Full Documentation](https://docs.autoflow.com)

---

**Happy Automating! 🤖**
