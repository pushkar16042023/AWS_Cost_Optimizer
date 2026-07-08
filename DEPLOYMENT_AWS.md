# CloudSavvy — AWS Deployment Guide

Deploy CloudSavvy fully on AWS:

| Component | AWS Service |
|-----------|-------------|
| Frontend (React) | **S3** + **CloudFront** |
| API (FastAPI) | **App Runner** (Docker) |
| Database | **RDS PostgreSQL** |
| Container image | **ECR** |

**Region used in examples:** `eu-north-1` (change if you use another region).

---

## Architecture

```
Browser
   │
   ▼
CloudFront ──► S3 (static React build)
   │
   │  API calls (HTTPS)
   ▼
App Runner ──► RDS PostgreSQL
   │
   └──► AWS APIs (EC2, S3, Lambda, etc.) via IAM role
```

---

## Prerequisites

- AWS account with admin or sufficient IAM permissions
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) installed and configured (`aws configure`)
- [Docker](https://docs.docker.com/get-docker/) installed (to build the API image)
- GitHub repo already pushed (you have this)
- Local project working (`uvicorn`, `npm run dev`)

### Estimated monthly cost (rough)

| Service | Dev / small | Notes |
|---------|-------------|-------|
| RDS `db.t3.micro` | ~$15–20 | Free tier eligible 12 months (750 hrs) |
| App Runner | ~$5–15 | Scales to zero-ish; 1 vCPU / 2 GB |
| S3 + CloudFront | ~$1–5 | Low traffic |
| ECR | ~$1 | Small image storage |

Use **AWS Cost Explorer** and set a billing alarm before you start.

---

## Before you deploy — 2 code fixes (do locally first)

### 1. Frontend API URL

In `frontend/src/App.jsx`, change:

```js
const API_URL = "http://localhost:8000";
```

to:

```js
const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
```

You will set `VITE_API_URL` at **build time** to your App Runner URL (Step 8).

### 2. Backend CORS

In `app/api.py`, replace `allow_origins=["*"]` with an env-driven list.

At the top of `app/api.py` (after imports):

```python
import os

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
```

Then change the middleware to:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

In App Runner (Step 6), set:

```
CORS_ORIGINS=https://YOUR_CLOUDFRONT_DOMAIN.cloudfront.net
```

If you add a custom domain later, comma-separate both URLs.

Commit and push these changes before building the Docker image.

---

## Step 1 — RDS PostgreSQL

### 1.1 Create the database (Console)

1. AWS Console → **RDS** → **Create database**
2. **Standard create** → Engine: **PostgreSQL** (15 or 16)
3. Template: **Free tier** (if eligible) or **Dev/Test**
4. DB instance: `db.t3.micro`
5. Settings:
   - DB identifier: `cloudsavvy-db`
   - Master username: `cloudsavvy`
   - Master password: *(strong password — save it)*
6. Storage: 20 GB gp3 (default is fine)
7. Connectivity:
   - VPC: default VPC
   - **Public access: Yes** *(simplest for first deploy; lock down SG in 1.2)*
   - VPC security group: **Create new** → name `cloudsavvy-rds-sg`
8. Initial database name: `cloudsavvy_db`
9. Create database

Wait until status is **Available**. Note the **Endpoint** (e.g. `cloudsavvy-db.xxxx.eu-north-1.rds.amazonaws.com`).

### 1.2 Security group (RDS)

1. EC2 → **Security Groups** → `cloudsavvy-rds-sg`
2. **Inbound rules** → Add rule:
   - Type: PostgreSQL
   - Port: 5432
   - Source: **Your IP** (for initial schema setup from laptop)
   - Later: also allow the **App Runner VPC connector** security group (Step 5)

### 1.3 Apply schema (from your laptop)

```bash
export DATABASE_URL="postgresql://cloudsavvy:YOUR_PASSWORD@YOUR_RDS_ENDPOINT:5432/cloudsavvy_db"

psql "$DATABASE_URL" -f app/schema.sql
```

Verify:

```bash
psql "$DATABASE_URL" -c "\dt"
```

You should see `aws_resources`, `cost_recommendations`, etc.

---

## Step 2 — ECR (container registry)

Replace `ACCOUNT_ID` with your 12-digit AWS account ID.

```bash
aws ecr create-repository \
  --repository-name cloudsavvy-api \
  --region eu-north-1
```

Login Docker to ECR:

```bash
aws ecr get-login-password --region eu-north-1 | \
  docker login --username AWS --password-stdin ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com
```

---

## Step 3 — Build and push API image

From the **project root** (where `Dockerfile` lives):

```bash
docker build -t cloudsavvy-api .

docker tag cloudsavvy-api:latest \
  ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com/cloudsavvy-api:latest

docker push ACCOUNT_ID.dkr.ecr.eu-north-1.amazonaws.com/cloudsavvy-api:latest
```

---

## Step 4 — IAM role for App Runner (AWS API access)

The crawler needs permission to call EC2, RDS, S3, Lambda, STS.

### 4.1 Create policy

IAM → **Policies** → **Create policy** → JSON:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "ec2:DescribeAddresses",
        "ec2:DescribeVolumes",
        "rds:DescribeDBInstances",
        "s3:ListAllMyBuckets",
        "s3:GetBucketLocation",
        "lambda:ListFunctions",
        "sts:GetCallerIdentity"
      ],
      "Resource": "*"
    }
  ]
}
```

Name: `CloudSavvyCrawlerPolicy`

### 4.2 Create role for App Runner

IAM → **Roles** → **Create role**

- Trusted entity: **AWS service** → **App Runner** → **App Runner instance**
- Attach: `CloudSavvyCrawlerPolicy`
- Name: `CloudSavvyAppRunnerInstanceRole`

You will attach this role when creating the App Runner service.

---

## Step 5 — App Runner (API)

### 5.1 VPC connector (recommended — API talks to private RDS)

If RDS is **not** publicly accessible, or you want better security:

1. App Runner → **VPC connectors** → **Create**
2. VPC: default
3. Subnets: pick **2+ private or public subnets** in the same VPC as RDS
4. Security group: create `cloudsavvy-apprunner-sg`
5. Create connector

Then update **RDS security group** inbound: PostgreSQL from `cloudsavvy-apprunner-sg`.

If RDS is **public** with SG locked to your IP + App Runner SG, you can skip VPC connector for the first test.

### 5.2 Create App Runner service

1. App Runner → **Create service**
2. **Container registry** → Amazon ECR → select `cloudsavvy-api:latest`
3. Deployment: **Manual** (or automatic on ECR push later)
4. Service name: `cloudsavvy-api`
5. Port: `8000`
6. **Environment variables:**

| Key | Value |
|-----|-------|
| `DATABASE_URL` | `postgresql://cloudsavvy:PASSWORD@RDS_ENDPOINT:5432/cloudsavvy_db` |
| `AWS_REGION` | `eu-north-1` |
| `CORS_ORIGINS` | `https://YOUR_CLOUDFRONT_URL.cloudfront.net` *(update after Step 7)* |

7. **Instance role:** `CloudSavvyAppRunnerInstanceRole`

   With an instance role, you do **not** need `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` on App Runner — boto3 uses the role automatically.

8. CPU/Memory: 1 vCPU, 2 GB (adjust as needed)
9. Health check path: `/health`
10. Create and wait until **Running**

Copy the **Default domain**, e.g.:

```
https://xxxxxxxx.eu-north-1.awsapprunner.com
```

Test:

```bash
curl https://xxxxxxxx.eu-north-1.awsapprunner.com/health
curl https://xxxxxxxx.eu-north-1.awsapprunner.com/api/dashboard
```

---

## Step 6 — Populate data (crawler + recommendations)

App Runner does not run `main.py` automatically. Options:

### Option A — Run locally pointing at RDS

```bash
export DATABASE_URL="postgresql://cloudsavvy:PASSWORD@RDS_ENDPOINT:5432/cloudsavvy_db"
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_REGION="eu-north-1"

python main.py
python -m app.main
```

### Option B — One-off ECS task / EC2 / CloudShell

Same commands with env vars set in that environment.

Refresh the API:

```bash
curl https://YOUR_APPRUNNER_URL/api/dashboard
```

`resource_count` should be > 0 after a successful crawl.

---

## Step 7 — S3 bucket (frontend)

```bash
aws s3 mb s3://cloudsavvy-frontend-UNIQUE_SUFFIX --region eu-north-1
```

Replace `UNIQUE_SUFFIX` (S3 names are globally unique).

**Block public access** — keep all four blocks ON. CloudFront will access via OAC, not public S3.

---

## Step 8 — Build frontend

From `frontend/`:

```bash
cd frontend
npm install

VITE_API_URL=https://YOUR_APPRUNNER_URL npm run build
```

Example:

```bash
VITE_API_URL=https://abc123.eu-north-1.awsapprunner.com npm run build
```

Output is in `frontend/dist/`.

Upload:

```bash
aws s3 sync dist/ s3://cloudsavvy-frontend-UNIQUE_SUFFIX/ --delete
```

---

## Step 9 — CloudFront

1. CloudFront → **Create distribution**
2. **Origin domain:** select your S3 bucket (not the website endpoint)
3. **Origin access:** Origin access control (OAC) → create new OAC
4. Apply the bucket policy CloudFront suggests (copy JSON to S3 bucket permissions)
5. **Default root object:** `index.html`
6. **Viewer protocol policy:** Redirect HTTP to HTTPS
7. Create distribution

### SPA routing (required for React)

CloudFront → your distribution → **Error pages**:

| HTTP error | Response page | Response code |
|------------|---------------|---------------|
| 403 | `/index.html` | 200 |
| 404 | `/index.html` | 200 |

Copy the **Distribution domain name**, e.g. `d1234abcd.cloudfront.net`.

### Update CORS on App Runner

Go back to App Runner → **Configuration** → **Environment variables**:

```
CORS_ORIGINS=https://d1234abcd.cloudfront.net
```

Deploy the new revision.

Open in browser:

```
https://d1234abcd.cloudfront.net
```

---

## Step 10 — GitHub secrets (CI/CD, optional)

If you use GitHub Actions later:

| Secret | Purpose |
|--------|---------|
| `AWS_ACCESS_KEY_ID` | Deploy to S3 / ECR |
| `AWS_SECRET_ACCESS_KEY` | Deploy to S3 / ECR |
| `AWS_REGION` | `eu-north-1` |
| `DATABASE_URL` | Migrations / one-off jobs only — **not** in frontend repo workflows |
| `VITE_API_URL` | Frontend build in CI |

Never commit `.env`. Your `.gitignore` should include `.env`.

---

## Step 11 — Custom domain (optional)

1. **CloudFront** → Alternate domain name (CNAME): `app.yourdomain.com`
2. Request certificate in **ACM (us-east-1 only)** for CloudFront
3. Route 53 (or your DNS): CNAME `app.yourdomain.com` → CloudFront domain
4. Add `https://app.yourdomain.com` to `CORS_ORIGINS` on App Runner

---

## Checklist

- [ ] RDS created, schema applied
- [ ] ECR repo created, image pushed
- [ ] App Runner running, `/health` returns OK
- [ ] IAM instance role attached (no hardcoded AWS keys on server)
- [ ] `CORS_ORIGINS` set to CloudFront URL
- [ ] Frontend built with `VITE_API_URL` pointing to App Runner
- [ ] S3 synced, CloudFront created with SPA error pages
- [ ] Crawler + recommendations run once against RDS
- [ ] Dashboard shows real data in browser

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| Frontend shows "Failed to fetch" | Wrong `VITE_API_URL` at build time | Rebuild with correct App Runner URL, re-sync S3, invalidate CloudFront cache |
| CORS error in browser | `CORS_ORIGINS` mismatch | Must exactly match CloudFront URL (`https://`, no trailing slash) |
| API 500 on dashboard | RDS connection failed | Check `DATABASE_URL`, security groups, VPC connector |
| Empty tables | Crawler never run | Run `python main.py` against production RDS |
| App Runner unhealthy | Wrong port | Ensure container listens on `8000`, health check `/health` |
| CloudFront blank page | Missing `index.html` error rules | Add 403/404 → `/index.html` → 200 |
| Crawler fails on App Runner | Missing IAM permissions | Check `CloudSavvyCrawlerPolicy` on instance role |

### Invalidate CloudFront after frontend update

```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DIST_ID \
  --paths "/*"
```

### App Runner logs

App Runner → your service → **Logs** → view application and system logs.

---

## Security hardening (after first successful deploy)

1. RDS **public access: No** + VPC connector only
2. Rotate RDS password; use Secrets Manager for `DATABASE_URL`
3. Restrict `CORS_ORIGINS` to your exact domain(s) only
4. Enable RDS encryption at rest (default on new instances)
5. Set AWS Budgets alert at $10 / $25 / $50
6. Remove `AWS_ACCESS_KEY_ID` from anywhere except local dev

---

## Quick reference — URLs

| What | URL |
|------|-----|
| Frontend | `https://YOUR_DIST.cloudfront.net` |
| API | `https://YOUR_SERVICE.awsapprunner.com` |
| API docs | `https://YOUR_SERVICE.awsapprunner.com/docs` |
| Health | `https://YOUR_SERVICE.awsapprunner.com/health` |

---

## Local development (unchanged)

```bash
# Terminal 1
uvicorn app.api:app --reload

# Terminal 2
cd frontend && npm run dev
```

Local: http://localhost:3000 → API http://localhost:8000
