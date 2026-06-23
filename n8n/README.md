# n8n Workflows

These JSON files are exported n8n workflow definitions. Import them into your n8n instance without rebuilding manually.

## Workflows

| File | Purpose | Trigger |
|---|---|---|
| `news-ingestion.json` | Fetch news from NewsAPI every 4 hours → POST to SCRIP server | Cron: every 4h |
| `alert-email.json` | Receive alert webhook → send Gmail for critical/high alerts | Webhook POST |
| `weekly-report.json` | Generate executive reports for all orgs | Cron: Monday 8AM |

## How to Import

1. Open your n8n instance at `http://localhost:5678`
2. Go to **Workflows** → **Import from file**
3. Select any `.json` file from this directory
4. Update the credentials (Gmail, HTTP Auth) after import

## Required Environment Variables in n8n

Set these in n8n's **Settings → Environment Variables**:

```
NEWSAPI_KEY          = your NewsAPI key (https://newsapi.org)
NODE_SERVER_URL      = http://localhost:5000  (or Docker service name: http://server:5000)
INTERNAL_SECRET      = same value as server/.env INTERNAL_SECRET
ALERT_EMAIL_TO       = recipient email for alert notifications
CLIENT_URL           = http://localhost:5173  (frontend URL)
```

## Gmail Credential Setup

1. In n8n, go to **Credentials** → **New** → **Gmail OAuth2**
2. Follow the Google OAuth2 setup instructions
3. Assign the credential to the `alert-email` workflow's **Send Email** node

## Testing the News Ingestion Workflow

After import, you can trigger it manually:
1. Open `news-ingestion` workflow
2. Click **Execute Workflow** (top right)
3. Check the SCRIP server logs — you should see articles being queued

## Webhook URL for Alert Email

After importing `alert-email.json`, get the webhook URL:
1. Open the workflow
2. Click the **Alert Webhook** node
3. Copy the **Production URL** (format: `https://your-n8n.com/webhook/scrip-alert`)
4. Add this URL to your Node.js server config as `N8N_ALERT_WEBHOOK_URL`
