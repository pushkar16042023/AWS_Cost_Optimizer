import boto3
from dotenv import load_dotenv
import os

load_dotenv()

ec2 = boto3.client(
    'ec2',
    region_name=os.getenv('AWS_REGION', 'eu-north-1'),
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
)

try:
    response = ec2.describe_instances()
    instances = []

    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            instances.append({
                'id': instance['InstanceId'],
                'type': instance['InstanceType'],
                'state': instance['State']['Name']
            })
    print(f"✅ Success! Found {len(instances)} EC2 instances")
    for inst in instances:
        print(f"  - {inst['id']} ({inst['type']}) - {inst['state']}")
        
except Exception as e:
    print(f"❌ Error: {e}")