"""
CloudWatch Metrics Debug Script
Loads AWS credentials from .env
Fetches EC2 CPU metrics
Saves raw AWS response into JSON
"""

import boto3
import json
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os


# =========================
# LOAD .env VARIABLES
# =========================

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")

# Your EC2 Instance ID
INSTANCE_ID = "i-xxxxxxxxxxxxx"


# =========================
# DEBUG PRINTS
# =========================

print("\n===== CONFIG =====")
print("AWS REGION:", AWS_REGION)
print("INSTANCE ID:", INSTANCE_ID)
print("ACCESS KEY EXISTS:", AWS_ACCESS_KEY_ID is not None)
print("SECRET KEY EXISTS:", AWS_SECRET_ACCESS_KEY is not None)


# =========================
# CREATE CLOUDWATCH CLIENT
# =========================

cloudwatch = boto3.client(
    "cloudwatch",
    region_name=AWS_REGION,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY
)


# =========================
# TIME RANGE
# =========================

end_time = datetime.utcnow()
start_time = end_time - timedelta(hours=24)

print("\n===== TIME RANGE =====")
print("Start Time:", start_time)
print("End Time:", end_time)


# =========================
# OPTIONAL TEST
# Verify CloudWatch access
# =========================

try:
    print("\n===== TESTING CLOUDWATCH ACCESS =====")

    metrics = cloudwatch.list_metrics(
        Namespace="AWS/EC2"
    )

    print("✅ CloudWatch access working")
    print("Total metrics returned:", len(metrics.get("Metrics", [])))

except Exception as e:
    print("\n❌ CLOUDWATCH ACCESS FAILED")
    print(e)
    exit()


# =========================
# MAIN METRIC FETCH
# =========================

try:

    print("\n===== FETCHING CPU METRICS =====")

    response = cloudwatch.get_metric_statistics(
        Namespace="AWS/EC2",
        MetricName="CPUUtilization",
        Dimensions=[
            {
                "Name": "InstanceId",
                "Value": INSTANCE_ID
            }
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=3600,
        Statistics=["Average", "Maximum", "Minimum"]
    )

    print("\n✅ API CALL SUCCESS")

    # =========================
    # PRINT RAW RESPONSE
    # =========================

    print("\n===== RAW RESPONSE =====")

    print(json.dumps(response, indent=4, default=str))

    # =========================
    # SAVE TO FILE
    # =========================

    with open("cloudwatch_response.json", "w") as f:
        json.dump(response, f, indent=4, default=str)

    print("\n✅ Saved response to cloudwatch_response.json")

    # =========================
    # PRINT DATAPOINTS
    # =========================

    datapoints = response.get("Datapoints", [])

    print("\n===== DATAPOINTS =====")

    if datapoints:

        for i, dp in enumerate(datapoints):

            print(f"\nDatapoint #{i+1}")
            print("Timestamp :", dp.get("Timestamp"))
            print("Average   :", dp.get("Average"))
            print("Maximum   :", dp.get("Maximum"))
            print("Minimum   :", dp.get("Minimum"))
            print("Unit      :", dp.get("Unit"))

    else:
        print("⚠️ No datapoints found")

except Exception as e:

    print("\n❌ METRIC FETCH FAILED")
    print(type(e).__name__)
    print(e)