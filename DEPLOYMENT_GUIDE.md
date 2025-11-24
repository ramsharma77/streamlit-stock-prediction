# Quick Deployment Guide

## Local Testing (5 minutes)

```bash
cd streamlit-stock-prediction
pip install -r requirements.txt
streamlit run app.py
```

Access at: http://localhost:8501

## GCP Cloud Run Deployment (15 minutes)

### 1. Prerequisites
```bash
# Install gcloud CLI if not already installed
# https://cloud.google.com/sdk/docs/install

# Login and set project
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### 2. Enable APIs
```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
```

### 3. Build & Deploy
```bash
# Build and deploy in one command
gcloud run deploy stock-prediction-app \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1 \
  --max-instances 10
```

### 4. Get URL
```bash
gcloud run services describe stock-prediction-app \
  --region us-central1 \
  --format 'value(status.url)'
```

## Testing the App

1. Enter ticker: SPY
2. Click Predict
3. View 30 historical + 1 predicted candle
4. Try other tickers: AAPL, TSLA, NVDA, QQQ

## Troubleshooting

**Error: "Model file not found"**
- Ensure `lr_model_SPY_*.pkl` files are in the directory
- Check Dockerfile copies them correctly

**Error: "No data returned for ticker"**
- Verify ticker exists on Yahoo Finance
- Check internet connectivity

**Cloud Run build fails**
- Check Dockerfile syntax
- Ensure all dependencies in requirements.txt

## Cost Management

- Set max-instances to control costs
- Enable autoscaling with min-instances=0 for zero cost when idle
- Monitor usage in GCP Console

## Next Steps

1. Add custom domain
2. Enable authentication
3. Set up monitoring/alerts
4. Add more base models (QQQ, TSLA)
