import json

from app.database import Database
from app.services.pricing import AWSPricing


class RecommendationEngine:

    def __init__(self):
        self.db = Database()
        self.pricing = AWSPricing()

    def _parse_metadata(self, resource):
        metadata = resource[5]
        if isinstance(metadata, str):
            return json.loads(metadata)
        return metadata or {}

    def analyze_ec2_instances(self) -> int:
        print("\nAnalyzing EC2 instances...")
        count = 0
        resources = self.db.get_resources_by_type("EC2")

        for resource in resources:
            resource_id = resource[3]
            metadata = self._parse_metadata(resource)
            instance_type = metadata.get("instance_type")
            state = metadata.get("state")
            cpu = resource[8]

            if cpu and cpu < 10 and instance_type:
                current_cost = float(resource[6] or 0) or self.pricing.calculate_ec2_cost(instance_type)
                smaller_type = self.pricing.downsize_ec2(instance_type)

                if smaller_type:
                    optimized_cost = self.pricing.calculate_ec2_cost(smaller_type)
                    if current_cost > optimized_cost:
                        self.db.insert_recommendation(
                            resource_id=resource_id,
                            rec_type="downsize_ec2",
                            description=(
                                f"EC2 CPU only {cpu}%. Downsize from {instance_type} to {smaller_type}"
                            ),
                            current_cost=current_cost,
                            optimized_cost=optimized_cost,
                            risk_level="LOW",
                        )
                        count += 1

            if state == "stopped" and instance_type:
                current_cost = float(resource[6] or 0) or self.pricing.calculate_ec2_cost(instance_type)
                self.db.insert_recommendation(
                    resource_id=resource_id,
                    rec_type="terminate_ec2",
                    description="EC2 instance is stopped. Terminate or snapshot to save costs",
                    current_cost=current_cost,
                    optimized_cost=0,
                    risk_level="MEDIUM",
                )
                count += 1

        print(f"   Generated {count} EC2 recommendations")
        return count

    def analyze_rds_databases(self) -> int:
        print("\nAnalyzing RDS databases...")
        count = 0
        resources = self.db.get_resources_by_type("RDS")

        for resource in resources:
            resource_id = resource[3]
            metadata = self._parse_metadata(resource)
            instance_class = metadata.get("db_instance_class")
            storage_gb = metadata.get("storage_gb", resource[10])
            cpu = resource[8]

            if cpu and cpu < 5 and instance_class:
                current_cost = float(resource[6] or 0) or self.pricing.calculate_rds_cost(
                    instance_class, storage_gb or 0
                )
                smaller_class = self.pricing.downsize_rds(instance_class)

                if smaller_class:
                    optimized_cost = self.pricing.calculate_rds_cost(smaller_class, storage_gb or 0)
                    if current_cost > optimized_cost:
                        self.db.insert_recommendation(
                            resource_id=resource_id,
                            rec_type="downsize_rds",
                            description=(
                                f"RDS CPU only {cpu}%. Downsize from {instance_class} to {smaller_class}"
                            ),
                            current_cost=current_cost,
                            optimized_cost=optimized_cost,
                            risk_level="MEDIUM",
                        )
                        count += 1

        print(f"   Generated {count} RDS recommendations")
        return count

    def analyze_s3_buckets(self) -> int:
        print("\nAnalyzing S3 buckets...")
        count = 0
        resources = self.db.get_resources_by_type("S3")

        for resource in resources:
            resource_id = resource[3]
            storage_gb = resource[10]

            if not storage_gb:
                self.db.insert_recommendation(
                    resource_id=resource_id,
                    rec_type="delete_s3_bucket",
                    description=f"S3 bucket '{resource_id}' appears empty. Delete to clean up",
                    current_cost=0,
                    optimized_cost=0,
                    risk_level="HIGH",
                )
                count += 1
            elif storage_gb > 1000:
                current_cost = self.pricing.calculate_s3_cost(storage_gb)
                glacier_cost = storage_gb * 0.004

                if current_cost > glacier_cost:
                    self.db.insert_recommendation(
                        resource_id=resource_id,
                        rec_type="migrate_to_glacier",
                        description=(
                            f"S3 bucket is {storage_gb}GB. Move old data to Glacier for ~80% savings"
                        ),
                        current_cost=current_cost,
                        optimized_cost=glacier_cost,
                        risk_level="MEDIUM",
                    )
                    count += 1

        print(f"   Generated {count} S3 recommendations")
        return count

    def analyze_lambda_functions(self) -> int:
        print("\nAnalyzing Lambda functions...")
        count = 0
        resources = self.db.get_resources_by_type("Lambda")

        for resource in resources:
            resource_id = resource[3]
            metadata = self._parse_metadata(resource)
            function_name = metadata.get("function_name", "")

            if "test" in function_name.lower():
                self.db.insert_recommendation(
                    resource_id=resource_id,
                    rec_type="delete_lambda",
                    description=(
                        f"Lambda function '{function_name}' appears to be test/unused. Delete to save costs"
                    ),
                    current_cost=0.50,
                    optimized_cost=0,
                    risk_level="HIGH",
                )
                count += 1

        print(f"   Generated {count} Lambda recommendations")
        return count

    def analyze_elastic_ips(self) -> int:
        print("\nAnalyzing Elastic IPs...")
        count = 0
        resources = self.db.get_resources_by_type("ElasticIP")

        for resource in resources:
            resource_id = resource[3]
            metadata = self._parse_metadata(resource)
            is_associated = metadata.get("associated", False)
            public_ip = metadata.get("public_ip")

            if not is_associated:
                current_cost = float(resource[6] or 0) or self.pricing.calculate_elastic_ip_cost(False)
                self.db.insert_recommendation(
                    resource_id=resource_id,
                    rec_type="release_elastic_ip",
                    description=(
                        f"Elastic IP {public_ip} is not associated with any instance. Release to save money"
                    ),
                    current_cost=current_cost,
                    optimized_cost=0,
                    risk_level="LOW",
                )
                count += 1

        print(f"   Generated {count} Elastic IP recommendations")
        return count

    def analyze_ebs_volumes(self) -> int:
        print("\nAnalyzing EBS volumes...")
        count = 0
        resources = self.db.get_resources_by_type("EBS")

        for resource in resources:
            resource_id = resource[3]
            metadata = self._parse_metadata(resource)
            is_attached = metadata.get("attached", False)
            size_gb = metadata.get("size_gb") or resource[10]

            if not is_attached:
                current_cost = float(resource[6] or 0) or self.pricing.calculate_ebs_cost(size_gb or 0)
                self.db.insert_recommendation(
                    resource_id=resource_id,
                    rec_type="delete_ebs_volume",
                    description=(
                        f"EBS volume {size_gb}GB is unattached. Delete to save ${current_cost:.2f}/month"
                    ),
                    current_cost=current_cost,
                    optimized_cost=0,
                    risk_level="MEDIUM",
                )
                count += 1

        print(f"   Generated {count} EBS recommendations")
        return count

    def generate_all_recommendations(self) -> dict:
        print("\n" + "=" * 60)
        print("GENERATING RECOMMENDATIONS")
        print("=" * 60)

        results = {
            "ec2": self.analyze_ec2_instances(),
            "rds": self.analyze_rds_databases(),
            "s3": self.analyze_s3_buckets(),
            "lambda": self.analyze_lambda_functions(),
            "elastic_ips": self.analyze_elastic_ips(),
            "ebs": self.analyze_ebs_volumes(),
        }

        total = sum(results.values())
        recs = self.db.get_recommendations()
        total_monthly_savings = sum(float(rec[6] or 0) for rec in recs)
        total_annual_savings = total_monthly_savings * 12

        print("\n" + "=" * 60)
        print("RECOMMENDATIONS SUMMARY")
        print("=" * 60)
        for key, value in results.items():
            print(f"{key}: {value}")
        print("-" * 60)
        print(f"TOTAL RECOMMENDATIONS: {total}")
        print(f"Potential Monthly Savings: ${total_monthly_savings:.2f}")
        print(f"Potential Annual Savings: ${total_annual_savings:.2f}")
        print("=" * 60 + "\n")

        self.db.close()
        return results
