import boto3
import json
import os
from dotenv import load_dotenv

load_dotenv()

lambdac = boto3.client(
    'lambda',
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    region_name=os.getenv('AWS_REGION')
)
response = lambdac.list_functions()
with open("lambda_api_reponse","w") as f:
    json.dump(response, f, indent=2,default = str)