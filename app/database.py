import psycopg2
import json
from datetime import datetime
from app.config import DATABASE_URL


class Database:

    def __init__(self):
        self.conn = None
        self.cursor = None
        self.connect()

    def connect(self):
        try:
            self.conn = psycopg2.connect(DATABASE_URL)
            self.cursor = self.conn.cursor()
            print("Connected to PostgreSQL")
        except Exception as e:
            print(f"Connection failed: {e}")
            raise

    def close(self):
        if self.cursor:
            self.cursor.close()

        if self.conn:
            self.conn.close()

    def execute(self, query, params=None):
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)

            self.conn.commit()
            return self.cursor

        except Exception as e:
            self.conn.rollback()
            print(f"Execution failed: {e}")
            raise

    # ===============================
    # Helper Methods
    # ===============================

    def fetch_all(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchall()

    def fetch_one(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchone()

    # ===============================
    # Resource Operations
    # ===============================

    def insert_resources(
        self,
        account_id,
        resource_type,
        resource_id,
        resource_name,
        metadata,
        cost=0,
        cpu=None,
        memory=None,
        storage=None
    ):
        query = """
        INSERT INTO aws_resources
        (
            account_id,
            resource_type,
            resource_id,
            resource_name,
            metadata,
            current_monthly_cost,
            cpu_utilization,
            memory_utilization,
            storage_gb,
            updated_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

        ON CONFLICT(resource_id)
        DO UPDATE SET
            resource_name = EXCLUDED.resource_name,
            metadata = EXCLUDED.metadata,
            current_monthly_cost = EXCLUDED.current_monthly_cost,
            cpu_utilization = EXCLUDED.cpu_utilization,
            memory_utilization = EXCLUDED.memory_utilization,
            storage_gb = EXCLUDED.storage_gb,
            updated_at = CURRENT_TIMESTAMP
        """

        metadata_json = json.dumps(metadata)

        self.execute(
            query,
            (
                account_id,
                resource_type,
                resource_id,
                resource_name,
                metadata_json,
                cost,
                cpu,
                memory,
                storage,
                datetime.utcnow()
            )
        )

    def get_all_resources(self):
        query = "SELECT * FROM aws_resources"
        return self.fetch_all(query)

    def get_resources_by_type(self, resource_type):
        query = """
        SELECT *
        FROM aws_resources
        WHERE resource_type = %s
        """
        return self.fetch_all(query, (resource_type,))

    def count_resources(self):
        query = """
        SELECT resource_type, COUNT(*)
        FROM aws_resources
        GROUP BY resource_type
        """
        return self.fetch_all(query)

    # ===============================
    # Metrics Operations
    # ===============================

    def insert_metric(
        self,
        resource_id,
        cpu=None,
        memory=None,
        storage=None,
        network=None
    ):
        query = """
        INSERT INTO metrics_history
        (
            resource_id,
            timestamp,
            cpu_utilization,
            memory_utilization,
            storage_gb,
            network_gb
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        self.execute(
            query,
            (
                resource_id,
                datetime.utcnow(),
                cpu,
                memory,
                storage,
                network
            )
        )

    # ===============================
    # Recommendation Operations
    # ===============================

    def insert_recommendation(
        self,
        resource_id,
        rec_type,
        description,
        current_cost,
        optimized_cost,
        risk_level='MEDIUM'
    ):
        """Insert a recommendation"""

        monthly_savings = current_cost - optimized_cost
        annual_savings = monthly_savings * 12

        query = """
        INSERT INTO cost_recommendations
        (
            resource_id,
            recommendation_type,
            description,
            current_monthly_cost,
            optimized_monthly_cost,
            monthly_savings,
            annual_savings,
            risk_level
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        self.execute(
            query,
            (
                resource_id,
                rec_type,
                description,
                current_cost,
                optimized_cost,
                monthly_savings,
                annual_savings,
                risk_level
            )
        )

    def get_recommendations(self):
        query = """
        SELECT *
        FROM cost_recommendations
        WHERE applied = FALSE
        """
        return self.fetch_all(query)