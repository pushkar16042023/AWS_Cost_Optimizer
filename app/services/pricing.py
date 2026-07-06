"""Simplified AWS pricing helpers for cost recommendations."""

# Approximate on-demand monthly costs (730 hrs) in us-east-1
EC2_MONTHLY = {
    "t2.micro": 8.47,
    "t2.small": 16.79,
    "t2.medium": 33.58,
    "t2.large": 67.15,
    "t3.micro": 7.59,
    "t3.small": 15.18,
    "t3.medium": 30.37,
    "t3.large": 60.74,
    "m5.large": 70.08,
    "m5.xlarge": 140.16,
}

RDS_MONTHLY = {
    "db.t3.micro": 12.41,
    "db.t3.small": 24.82,
    "db.t3.medium": 49.64,
    "db.t3.large": 99.28,
    "db.m5.large": 124.10,
}

EC2_DOWNSIZE = {
    "t3.large": "t3.medium",
    "t3.medium": "t3.small",
    "t3.small": "t3.micro",
    "t2.large": "t2.medium",
    "t2.medium": "t2.small",
    "t2.small": "t2.micro",
    "m5.xlarge": "m5.large",
}

RDS_DOWNSIZE = {
    "db.t3.large": "db.t3.medium",
    "db.t3.medium": "db.t3.small",
    "db.t3.small": "db.t3.micro",
    "db.m5.large": "db.t3.large",
}


class AWSPricing:
    def calculate_ec2_cost(self, instance_type: str) -> float:
        return EC2_MONTHLY.get(instance_type, 50.0)

    def downsize_ec2(self, instance_type: str):
        return EC2_DOWNSIZE.get(instance_type)

    def calculate_rds_cost(self, instance_class: str, storage_gb: float = 0) -> float:
        compute = RDS_MONTHLY.get(instance_class, 80.0)
        storage = (storage_gb or 0) * 0.115  # gp2 approx $/GB-month
        return compute + storage

    def downsize_rds(self, instance_class: str):
        return RDS_DOWNSIZE.get(instance_class)

    def calculate_s3_cost(self, storage_gb: float) -> float:
        return (storage_gb or 0) * 0.023

    def calculate_elastic_ip_cost(self, is_associated: bool) -> float:
        return 0.0 if is_associated else 3.65

    def calculate_ebs_cost(self, size_gb: float) -> float:
        return (size_gb or 0) * 0.10
