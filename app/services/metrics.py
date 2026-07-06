"""CloudWatch metrics fetcher (placeholder for Week 2 pipeline)."""

import boto3
from app.config import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION


class MetricsFetcher:
    def __init__(self):
        self.cloudwatch = boto3.client(
            "cloudwatch",
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        )

    def get_ec2_cpu_utilization(self, instance_id: str, days: int = 14) -> float:
        """Return average CPU utilization for an EC2 instance."""
        # Placeholder: real implementation would query CloudWatch GetMetricStatistics
        return 0.0
