import boto3
from app.config import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION
from app.database import Database
from app.services.pricing import AWSPricing


class AWSCrawler:

    def __init__(self):
        client_kwargs = {
            "region_name": AWS_REGION,
            "aws_access_key_id": AWS_ACCESS_KEY_ID,
            "aws_secret_access_key": AWS_SECRET_ACCESS_KEY,
        }
        self.ec2 = boto3.client("ec2", **client_kwargs)
        self.rds = boto3.client("rds", **client_kwargs)
        self.s3 = boto3.client("s3", **client_kwargs)
        self.lambda_client = boto3.client("lambda", **client_kwargs)
        self.sts = boto3.client("sts", **client_kwargs)
        self.db = Database()
        self.pricing = AWSPricing()

        try:
            self.account_id = self.sts.get_caller_identity()["Account"]
            print(f"Connected to AWS Account: {self.account_id}")
        except Exception as e:
            print(f"Failed to get AWS account ID: {e}")
            self.account_id = "000000000000"

    def crawl_ec2_instances(self) -> int:
        try:
            response = self.ec2.describe_instances()
            count = 0

            for reservation in response.get("Reservations", []):
                for instance in reservation.get("Instances", []):
                    resource_id = instance["InstanceId"]
                    instance_type = instance["InstanceType"]
                    state = instance["State"]["Name"]

                    name = "unnamed"
                    for tag in instance.get("Tags", []):
                        if tag.get("Key") == "Name":
                            name = tag.get("Value", name)
                            break

                    metadata = {
                        "instance_type": instance_type,
                        "state": state,
                        "region": instance["Placement"]["AvailabilityZone"],
                        "vpc_id": instance.get("VpcId"),
                        "subnet_id": instance.get("SubnetId"),
                        "launch_time": str(instance.get("LaunchTime", "")),
                    }

                    cost = 0 if state == "stopped" else self.pricing.calculate_ec2_cost(instance_type)

                    self.db.insert_resources(
                        account_id=self.account_id,
                        resource_type="EC2",
                        resource_id=resource_id,
                        resource_name=name,
                        metadata=metadata,
                        cost=cost,
                    )
                    count += 1

            print(f"   Found and stored {count} EC2 instances")
            return count
        except Exception as e:
            print(f"   Error crawling EC2: {e}")
            return 0

    def crawl_rds_databases(self) -> int:
        try:
            response = self.rds.describe_db_instances()
            count = 0

            for db_instance in response.get("DBInstances", []):
                resource_id = db_instance["DBInstanceIdentifier"]
                instance_class = db_instance["DBInstanceClass"]
                storage_gb = db_instance.get("AllocatedStorage", 0)

                metadata = {
                    "db_instance_class": instance_class,
                    "engine": db_instance["Engine"],
                    "storage_gb": storage_gb,
                    "status": db_instance["DBInstanceStatus"],
                    "availability_zone": db_instance.get("AvailabilityZone"),
                    "multi_az": db_instance.get("MultiAZ", False),
                }

                cost = self.pricing.calculate_rds_cost(instance_class, storage_gb)

                self.db.insert_resources(
                    account_id=self.account_id,
                    resource_type="RDS",
                    resource_id=resource_id,
                    resource_name=resource_id,
                    metadata=metadata,
                    cost=cost,
                    storage=storage_gb,
                )
                count += 1

            print(f"   Found and stored {count} RDS databases")
            return count
        except Exception as e:
            print(f"   Error crawling RDS: {e}")
            return 0

    def crawl_s3_buckets(self) -> int:
        try:
            response = self.s3.list_buckets()
            count = 0

            for bucket in response.get("Buckets", []):
                bucket_name = bucket["Name"]

                try:
                    location_response = self.s3.get_bucket_location(Bucket=bucket_name)
                    region = location_response.get("LocationConstraint") or "us-east-1"
                except Exception:
                    region = "unknown"

                metadata = {
                    "bucket_name": bucket_name,
                    "region": region,
                    "created": str(bucket.get("CreationDate", "")),
                }

                self.db.insert_resources(
                    account_id=self.account_id,
                    resource_type="S3",
                    resource_id=bucket_name,
                    resource_name=bucket_name,
                    metadata=metadata,
                )
                count += 1

            print(f"   Found and stored {count} S3 buckets")
            return count
        except Exception as e:
            print(f"   Error crawling S3: {e}")
            return 0

    def crawl_lambda_functions(self) -> int:
        print("\nCrawling Lambda functions...")
        try:
            response = self.lambda_client.list_functions()
            count = 0

            for func in response.get("Functions", []):
                resource_id = func["FunctionArn"]
                function_name = func["FunctionName"]
                memory_mb = func["MemorySize"]

                metadata = {
                    "function_name": function_name,
                    "runtime": func.get("Runtime"),
                    "memory_mb": memory_mb,
                    "timeout_seconds": func.get("Timeout"),
                    "handler": func.get("Handler"),
                    "last_modified": str(func.get("LastModified", "")),
                }

                self.db.insert_resources(
                    account_id=self.account_id,
                    resource_type="Lambda",
                    resource_id=resource_id,
                    resource_name=function_name,
                    metadata=metadata,
                    memory=memory_mb,
                )
                count += 1

            print(f"   Found and stored {count} Lambda functions")
            return count
        except Exception as e:
            print(f"   Error crawling Lambda: {e}")
            return 0

    def crawl_elastic_ips(self) -> int:
        print("\nCrawling Elastic IPs...")
        try:
            response = self.ec2.describe_addresses()
            count = 0

            for eip in response.get("Addresses", []):
                allocation_id = eip["AllocationId"]
                public_ip = eip["PublicIp"]
                is_associated = "AssociationId" in eip

                metadata = {
                    "public_ip": public_ip,
                    "associated": is_associated,
                    "instance_id": eip.get("InstanceId"),
                    "allocation_id": allocation_id,
                }

                cost = self.pricing.calculate_elastic_ip_cost(is_associated)

                self.db.insert_resources(
                    account_id=self.account_id,
                    resource_type="ElasticIP",
                    resource_id=allocation_id,
                    resource_name=f"EIP-{public_ip}",
                    metadata=metadata,
                    cost=cost,
                )
                count += 1

            print(f"   Found and stored {count} Elastic IPs")
            return count
        except Exception as e:
            print(f"   Error crawling Elastic IPs: {e}")
            return 0

    def crawl_ebs_volumes(self) -> int:
        print("\nCrawling EBS volumes...")
        try:
            response = self.ec2.describe_volumes()
            count = 0
            unattached_count = 0

            for volume in response.get("Volumes", []):
                volume_id = volume["VolumeId"]
                size_gb = volume["Size"]
                is_attached = len(volume.get("Attachments", [])) > 0

                if not is_attached:
                    unattached_count += 1

                metadata = {
                    "volume_id": volume_id,
                    "size_gb": size_gb,
                    "volume_type": volume["VolumeType"],
                    "state": volume["State"],
                    "attached": is_attached,
                    "availability_zone": volume.get("AvailabilityZone"),
                }

                cost = self.pricing.calculate_ebs_cost(size_gb)

                self.db.insert_resources(
                    account_id=self.account_id,
                    resource_type="EBS",
                    resource_id=volume_id,
                    resource_name=f"EBS-{volume_id}",
                    metadata=metadata,
                    cost=cost,
                    storage=size_gb,
                )
                count += 1

            print(f"   Found and stored {count} EBS volumes ({unattached_count} unattached)")
            return count
        except Exception as e:
            print(f"   Error crawling EBS: {e}")
            return 0

    def crawl_all(self) -> dict:
        print("\n" + "=" * 60)
        print("STARTING AWS CRAWL")
        print("=" * 60)

        results = {
            "ec2": self.crawl_ec2_instances(),
            "rds": self.crawl_rds_databases(),
            "s3": self.crawl_s3_buckets(),
            "lambda": self.crawl_lambda_functions(),
            "elastic_ips": self.crawl_elastic_ips(),
            "ebs": self.crawl_ebs_volumes(),
        }

        total = sum(results.values())

        print("\n" + "=" * 60)
        print("CRAWL SUMMARY")
        print("=" * 60)
        for key, value in results.items():
            print(f"{key}: {value}")
        print("-" * 60)
        print(f"TOTAL RESOURCES: {total}")
        print("=" * 60 + "\n")

        self._record_cost_snapshot()

        self.db.close()
        return results

    def _record_cost_snapshot(self):
        self.db.cursor.execute(
            "SELECT COALESCE(SUM(current_monthly_cost), 0), COUNT(*) FROM aws_resources"
        )
        current_monthly_cost, resource_count = self.db.cursor.fetchone()

        self.db.cursor.execute(
            """
            SELECT COALESCE(SUM(monthly_savings), 0), COUNT(*)
            FROM cost_recommendations
            WHERE applied = FALSE
            """
        )
        monthly_savings, recommendation_count = self.db.cursor.fetchone()

        current_monthly_cost = float(current_monthly_cost or 0)
        monthly_savings = float(monthly_savings or 0)
        optimized_monthly_cost = max(current_monthly_cost - monthly_savings, 0)

        self.db.insert_cost_snapshot(
            current_monthly_cost=current_monthly_cost,
            optimized_monthly_cost=optimized_monthly_cost,
            monthly_savings=monthly_savings,
            resource_count=resource_count,
            recommendation_count=recommendation_count,
        )

        print(
            f"Saved cost snapshot: current=${current_monthly_cost:.2f}, "
            f"optimized=${optimized_monthly_cost:.2f}"
        )
