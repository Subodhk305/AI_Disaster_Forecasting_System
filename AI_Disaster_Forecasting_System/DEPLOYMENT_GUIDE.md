# Deployment Guide

## Quick Start
```bash
# 1. Clone repository
git clone <repo-url>
cd AI_Disaster_Forecasting_System

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Start services
docker-compose up -d

# 4. Access dashboard
http://localhost:3000
```

## Training Models
```bash
python training_pipeline/train_hybrid_model.py
```

## Production Deployment
See README.md for AWS/GCP deployment instructions.