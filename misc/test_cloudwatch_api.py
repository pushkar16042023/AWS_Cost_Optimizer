import boto3
from datetime import datetime, timedelta
import json
import os

from dotenv import load_dotenv

# =====================================
# LOAD ENV VARIABLES
# =====================================

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")

# =====================================
# EC2 INSTANCE ID
# =====================================

INSTANCE_ID = "i-08e30ae257f932b92"  # Replace with your EC2 instance ID

# =====================================
# CREATE CLOUDWATCH CLIENT
# =====================================

cloudwatch = boto3.client(
    "cloudwatch",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

# =====================================
# DEFINE TIME RANGE
# Last 24 Hours
# =====================================

end_time = datetime.utcnow()
start_time = end_time - timedelta(hours=24)

# =====================================
# FETCH CLOUDWATCH METRICS
# =====================================

response = cloudwatch.get_metric_statistics(
    Namespace='AWS/EC2',

    MetricName='CPUUtilization',

    Dimensions=[
        {
            'Name': 'InstanceId',
            'Value': INSTANCE_ID
        }
    ],

    StartTime=start_time,
    EndTime=end_time,

    # 1 Hour Granularity
    Period=3600,

    Statistics=['Average']
)

# =====================================
# SORT DATAPOINTS
# =====================================

datapoints = sorted(
    response['Datapoints'],
    key=lambda x: x['Timestamp']
)

# =====================================
# PRINT OUTPUT
# =====================================

print("\n========== CPU UTILIZATION ==========\n")

for point in datapoints:
    timestamp = point['Timestamp']
    average_cpu = point['Average']

    print(f"Time: {timestamp}")
    print(f"Average CPU: {average_cpu:.2f}%")
    print("-" * 40)

# =====================================
# SAVE RAW RESPONSE
# =====================================

with open("cloudwatch_api_response.json", "w") as json_file:
    json.dump(
        response,
        json_file,
        default=str,
        indent=4
    )

print("\nCloudWatch API response saved to:")
print("cloudwatch_api_response.json")