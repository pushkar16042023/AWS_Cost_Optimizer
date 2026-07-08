# CloudSavvy — AWS Cost Optimization Platform

> **Deploy to AWS:** see **[DEPLOYMENT_AWS.md](./DEPLOYMENT_AWS.md)** for full step-by-step instructions (RDS + App Runner + S3 + CloudFront).

## 1. What changed (health-check fixes)

This section documents what was broken, what was fixed, and what is still incomplete.

### `app/services/metrics.py` — why it looks smaller

**I did not remove your CloudWatch code from the repo.** When the project was audited, `metrics.py` was **0 bytes on disk** (an empty file). Any code you had may have been open in the editor but not saved.

To unblock imports (`app/main.py` references `MetricsFetcher`), a **minimal stub** was added:

- Creates a CloudWatch boto3 client
- Exposes `get_ec2_cpu_utilization()` but it **always returns `0.0`** for now

The **real CloudWatch fetch logic** is still in the `misc/` test scripts (unchanged):

| File | Purpose |
|------|---------|
| `misc/test_metric_cloudwatch.py` | Full EC2 CPU fetch + saves `cloudwatch_response.json` |
| `misc/test_cloudwatch_api.py` | Similar CloudWatch CPU test with a real instance ID |

**Status:** `metrics.py` = stub only. Recommendations that depend on CPU (e.g. downsize EC2) will not trigger until CloudWatch is wired into `metrics.py`.

---

### Files recreated (were empty on disk)

These files existed in the project layout but had **no saved content**:

| File | What was added |
|------|----------------|
| `app/services/aws_crawler.py` | Crawls EC2, RDS, S3, Lambda, Elastic IPs, EBS → PostgreSQL |
| `app/services/pricing.py` | Simplified monthly cost estimates for recommendations |
| `app/services/metrics.py` | Stub only (see above) |
| `main.py` | Entry point: `python main.py` runs the AWS crawler |

---

### Files fixed (had bugs)

| File | Issue | Fix |
|------|-------|-----|
| `app/api.py` | Dashboard summed wrong DB column (`resource_id` instead of cost) | Uses SQL `SUM(current_monthly_cost)` |
| `app/api.py` | `/api/dashboard/top-recommendations` missing cost fields | Returns `current_monthly_cost` and `optimized_monthly_cost` |
| `app/services/recommendation.py` | Wrong imports, typos, wrong column indices, duplicate methods | Rewritten to use `app.database` and correct schema columns |
| `app/main.py` | Imported non-existent `app.services.recommendations` | Fixed to `app.services.recommendation` |
| `frontend/src/App.jsx` | Recommendations tab crashed on missing cost fields | Safe fallbacks with `?? 0` |
| `requirements.txt` | Missing `fastapi` and `uvicorn` | Added both |

---

### Current working status

| Component | Status | Notes |
|-----------|--------|-------|
| PostgreSQL + schema | ✅ Working | Tables: `aws_resources`, `cost_recommendations`, `metrics_history` |
| AWS crawler (`main.py`) | ✅ Working | Pulls live resources from your AWS account |
| Recommendation engine (`python -m app.main`) | ✅ Working | Generates recommendations from DB data |
| FastAPI (`uvicorn app.api:app`) | ✅ Working | All dashboard endpoints return 200 |
| React frontend (`npm run dev`) | ✅ Working | Builds and displays API data |
| CloudWatch metrics (`metrics.py`) | ⚠️ Stub only | Use `misc/test_metric_cloudwatch.py` to test CloudWatch |
| Recommendation deduplication | ⚠️ Not implemented | Re-running `python -m app.main` creates duplicate rows |
| Real CPU-based EC2/RDS downsizing | ⚠️ Blocked | Needs `metrics.py` wired to CloudWatch |

---

## 2. How to test each script individually

Run everything from the **project root** unless noted otherwise.

### Setup (once)

```bash
cd "/Users/pushkar/Desktop/AWS cost"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Ensure `.env` exists with:

```
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_REGION=eu-north-1
DATABASE_URL=postgresql://cloudsavvy:password123@localhost:5432/cloudsavvy_db
```

PostgreSQL must be running with the schema applied:

```bash
psql "$DATABASE_URL" -f app/schema.sql
```

---

### A. Infrastructure smoke tests (`misc/`)

These scripts test one thing at a time. They do **not** use the FastAPI app.

#### 1. AWS credentials + EC2 access

```bash
source venv/bin/activate
python misc/test_aws_connection.py
```

**Expect:** `✅ Success! Found N EC2 instances` with instance IDs listed.

**If it fails:** Check `.env` credentials and IAM permissions for `ec2:DescribeInstances`.

---

#### 2. PostgreSQL connection

```bash
source venv/bin/activate
python misc/test_db_connection.py
```

**Expect:** `✅ PostgreSQL connection successful!` and `1`.

**If it fails:** Start Postgres, verify `DATABASE_URL`, create DB/user if needed.

---

#### 3. EC2 API raw dump

```bash
source venv/bin/activate
cd misc
python test_ec2_api.py
```

**Expect:** `json written` and file `misc/ec2_api_response` created.

---

#### 4. Lambda API raw dump

```bash
source venv/bin/activate
cd misc
python test_lambda_api.py
```

**Expect:** `json written` and file `misc/lambda_api_reponse` created.

---

#### 5. CloudWatch access + CPU metrics (full test)

```bash
source venv/bin/activate
cd misc
```

Edit `test_metric_cloudwatch.py` line 26 — set `INSTANCE_ID` to a real instance ID (e.g. `i-08e30ae257f932b92`), then:

```bash
python test_metric_cloudwatch.py
```

**Expect:**

- `✅ CloudWatch access working`
- `✅ API CALL SUCCESS`
- `cloudwatch_response.json` saved
- Datapoints printed (or `⚠️ No datapoints found` if instance is new/stopped)

**If it fails:** IAM needs `cloudwatch:GetMetricStatistics` and `cloudwatch:ListMetrics`. EC2 instances must have detailed monitoring or wait ~15 min for first datapoints.

---

#### 6. CloudWatch API (alternate script)

```bash
source venv/bin/activate
cd misc
python test_cloudwatch_api.py
```

**Expect:** Similar to above; uses hardcoded instance ID on line 22.

---

### B. Application pipeline (main scripts)

Run in this order for a full data flow: **crawl → recommend → API → UI**.

#### 7. AWS crawler — populate database

```bash
source venv/bin/activate
python main.py
```

**Expect:**

```
Connected to AWS Account: <your-account-id>
STARTING AWS CRAWL
   Found and stored N EC2 instances
   ...
TOTAL RESOURCES: N
Crawl completed successfully!
```

**Verify in DB:**

```bash
psql "$DATABASE_URL" -c "SELECT resource_type, COUNT(*) FROM aws_resources GROUP BY resource_type;"
```

---

#### 8. Recommendation engine

```bash
source venv/bin/activate
python -m app.main
```

**Expect:**

```
GENERATING RECOMMENDATIONS
Analyzing EC2 instances...
   Generated N EC2 recommendations
...
TOTAL RECOMMENDATIONS: N
Potential Monthly Savings: $X.XX
Week 2 completed!
```

**Verify in DB:**

```bash
psql "$DATABASE_URL" -c "SELECT recommendation_type, monthly_savings, risk_level FROM cost_recommendations WHERE applied = FALSE;"
```

**Note:** Running this multiple times adds duplicate recommendations.

---

#### 9. FastAPI backend

```bash
source venv/bin/activate
uvicorn app.api:app --reload
```

**Expect:** Server on `http://localhost:8000`

**Quick checks (new terminal):**

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/dashboard
curl http://localhost:8000/api/resources?limit=5
curl http://localhost:8000/api/dashboard/top-recommendations?limit=5
curl http://localhost:8000/api/stats/savings
```

**Expect:** JSON responses with `"status":"healthy"` and non-error payloads. After crawling, `resource_count` should be > 0.

**Interactive docs:** http://localhost:8000/docs

---

#### 10. React frontend

```bash
cd frontend
npm install
npm run dev
```

**Expect:** App at `http://localhost:3000` (Vite default from `vite.config.js`).

**What to check:**

- Dashboard tab: cost cards and pie chart populate
- Recommendations tab: cards show savings (no crash)
- Resources tab: table lists crawled AWS resources
- Refresh button re-fetches from API

**Build test (production):**

```bash
cd frontend
npm run build
```

**Expect:** `✓ built` and `frontend/dist/` created.

---

### C. Direct Python module tests

#### 11. Test crawler import only

```bash
source venv/bin/activate
python -c "from app.services.aws_crawler import AWSCrawler; c = AWSCrawler(); print('OK', c.account_id)"
```

**Expect:** `Connected to PostgreSQL` and `OK <account-id>`.

---

#### 12. Test metrics stub (current state)

```bash
source venv/bin/activate
python -c "
from app.services.metrics import MetricsFetcher
m = MetricsFetcher()
print('CPU:', m.get_ec2_cpu_utilization('i-123'))
"
```

**Expect:** `CPU: 0.0` — confirms stub works, **not** real CloudWatch data.

---

#### 13. Test pricing module

```bash
source venv/bin/activate
python -c "
from app.services.pricing import AWSPricing
p = AWSPricing()
print('t3.micro:', p.calculate_ec2_cost('t3.micro'))
print('downsize t3.medium ->', p.downsize_ec2('t3.medium'))
"
```

**Expect:** Printed monthly cost and downsize suggestion.

---

## Typical end-to-end workflow

```bash
# 1. Activate env
source venv/bin/activate

# 2. Crawl AWS (if you want fresh data)
python main.py

# 3. Generate recommendations
python -m app.main

# 4. Start API (terminal 1)
uvicorn app.api:app --reload

# 5. Start frontend (terminal 2)
cd frontend && npm run dev
```

---

## Next step for `metrics.py`

To make CPU-based recommendations work, port the logic from `misc/test_metric_cloudwatch.py` into `app/services/metrics.py` (`get_ec2_cpu_utilization`), then call it from the crawler or recommendation engine to update `cpu_utilization` on each resource.
