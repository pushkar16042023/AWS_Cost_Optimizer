import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv()

ec2 = boto3.client(
    'ec2',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name=os.getenv('AWS_REGION')
)

response = ec2.describe_instances()

with open("ec2_api_response","w") as f:
    json.dump(response, f, indent=2, default = str)
print("json written")