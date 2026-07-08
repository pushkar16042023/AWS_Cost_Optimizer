from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import json
from app.database import Database
import os

CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    if origin.strip()
]
# Create FastAPI app
app = FastAPI(
    title="CloudSavvy API",
    description="AWS Cost Optimization Platform API",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
db = Database()


# ========== HEALTH CHECK ==========

@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "status": "ok",
        "message": "CloudSavvy API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


# ========== DASHBOARD ENDPOINTS ==========

@app.get("/api/dashboard")
async def get_dashboard():
    """
    Get dashboard summary
    - Current monthly cost
    - Optimized monthly cost
    - Potential savings
    - Number of recommendations
    """
    try:
        db.cursor.execute("SELECT COUNT(*) FROM aws_resources")
        resource_count = db.cursor.fetchone()[0]

        db.cursor.execute(
            "SELECT COALESCE(SUM(current_monthly_cost), 0) FROM aws_resources"
        )
        current_cost = float(db.cursor.fetchone()[0] or 0)

        db.cursor.execute(
            """
            SELECT COALESCE(SUM(monthly_savings), 0), COUNT(*)
            FROM cost_recommendations
            WHERE applied = FALSE
            """
        )
        savings_row = db.cursor.fetchone()
        total_monthly_savings = float(savings_row[0] or 0)
        recommendation_count = savings_row[1]
        total_annual_savings = total_monthly_savings * 12

        return {
            "current_monthly_cost": round(current_cost, 2),
            "optimized_monthly_cost": round(current_cost - total_monthly_savings, 2),
            "monthly_savings": round(total_monthly_savings, 2),
            "annual_savings": round(total_annual_savings, 2),
            "resource_count": resource_count,
            "recommendation_count": recommendation_count,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/dashboard/breakdown")
async def get_cost_breakdown():
    """
    Get cost breakdown by resource type
    Returns pie chart data
    """
    try:
        query = """
        SELECT resource_type, SUM(current_monthly_cost) as total_cost, COUNT(*) as count
        FROM aws_resources
        GROUP BY resource_type
        ORDER BY total_cost DESC
        """
        
        db.cursor.execute(query)
        results = db.cursor.fetchall()
        
        breakdown = []
        for result in results:
            breakdown.append({
                "name": result[0],
                "value": float(result[1]) if result[1] else 0,
                "count": result[2]
            })
        
        return breakdown
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/dashboard/cost-history")
async def get_cost_history(limit: int = 30):
    """Get real cost snapshot history for the dashboard trend chart."""
    try:
        query = """
        SELECT
            snapshot_time,
            current_monthly_cost,
            optimized_monthly_cost,
            monthly_savings,
            resource_count,
            recommendation_count
        FROM cost_snapshots
        ORDER BY snapshot_time DESC
        LIMIT %s
        """

        db.cursor.execute(query, (limit,))
        rows = list(reversed(db.cursor.fetchall()))

        history = []
        for row in rows:
            history.append(
                {
                    "label": row[0].strftime("%b %d %H:%M"),
                    "snapshot_time": row[0].isoformat(),
                    "current_monthly_cost": float(row[1] or 0),
                    "optimized_monthly_cost": float(row[2] or 0),
                    "monthly_savings": float(row[3] or 0),
                    "resource_count": row[4],
                    "recommendation_count": row[5],
                }
            )

        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/dashboard/top-recommendations")
async def get_top_recommendations(limit: int = 10):
    """Get top recommendations by savings"""
    try:
        query = """
        SELECT
            id, resource_id, recommendation_type, description,
            current_monthly_cost, optimized_monthly_cost,
            monthly_savings, annual_savings, risk_level
        FROM cost_recommendations
        WHERE applied = FALSE
        ORDER BY annual_savings DESC
        LIMIT %s
        """
        
        db.cursor.execute(query, (limit,))
        results = db.cursor.fetchall()
        recs = []
        
        for result in results:
            recs.append({
                "id": result[0],
                "resource_id": result[1],
                "recommendation_type": result[2],
                "description": result[3],
                "current_monthly_cost": float(result[4]) if result[4] else 0,
                "optimized_monthly_cost": float(result[5]) if result[5] else 0,
                "monthly_savings": float(result[6]) if result[6] else 0,
                "annual_savings": float(result[7]) if result[7] else 0,
                "risk_level": result[8]
            })
        
        return recs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== RESOURCES ENDPOINTS ==========

@app.get("/api/resources")
async def get_resources(resource_type: str = None, limit: int = 100):
    """Get all resources or filter by type"""
    try:
        if resource_type:
            query = """
            SELECT 
                id, account_id, resource_type, resource_id, resource_name,
                current_monthly_cost, cpu_utilization, memory_utilization,
                storage_gb, created_at
            FROM aws_resources
            WHERE resource_type = %s
            LIMIT %s
            """
            db.cursor.execute(query, (resource_type, limit))
        else:
            query = """
            SELECT 
                id, account_id, resource_type, resource_id, resource_name,
                current_monthly_cost, cpu_utilization, memory_utilization,
                storage_gb, created_at
            FROM aws_resources
            LIMIT %s
            """
            db.cursor.execute(query, (limit,))
        
        results = db.cursor.fetchall()
        
        resources = []
        for result in results:
            resources.append({
                "id": result[0],
                "account_id": result[1],
                "resource_type": result[2],
                "resource_id": result[3],
                "resource_name": result[4],
                "current_monthly_cost": float(result[5]) if result[5] else 0,
                "cpu_utilization": float(result[6]) if result[6] else 0,
                "memory_utilization": float(result[7]) if result[7] else 0,
                "storage_gb": float(result[8]) if result[8] else 0,
                "created_at": str(result[9]) if result[9] else None
            })
        
        return resources
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/resources/{resource_id}")
async def get_resource_detail(resource_id: str):
    """Get detailed information about a specific resource"""
    try:
        query = """
        SELECT 
            id, account_id, resource_type, resource_id, resource_name,
            metadata, current_monthly_cost, current_annual_cost,
            cpu_utilization, memory_utilization, storage_gb,
            created_at, updated_at
        FROM aws_resources
        WHERE resource_id = %s
        """
        
        db.cursor.execute(query, (resource_id,))
        result = db.cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail="Resource not found")
        
        # Parse metadata JSON
        metadata = json.loads(result[5]) if isinstance(result[5], str) else result[5]
        
        return {
            "id": result[0],
            "account_id": result[1],
            "resource_type": result[2],
            "resource_id": result[3],
            "resource_name": result[4],
            "metadata": metadata,
            "current_monthly_cost": float(result[6]) if result[6] else 0,
            "current_annual_cost": float(result[7]) if result[7] else 0,
            "cpu_utilization": float(result[8]) if result[8] else 0,
            "memory_utilization": float(result[9]) if result[9] else 0,
            "storage_gb": float(result[10]) if result[10] else 0,
            "created_at": str(result[11]) if result[11] else None,
            "updated_at": str(result[12]) if result[12] else None
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/resources/type/{resource_type}")
async def get_resources_by_type(resource_type: str):
    """Get all resources of a specific type"""
    try:
        resources = db.get_resources_by_type(resource_type)
        
        result = []
        for resource in resources:
            result.append({
                "resource_id": resource[3],
                "resource_name": resource[4],
                "resource_type": resource[2],
                "current_monthly_cost": float(resource[6]) if resource[6] else 0,
                "cpu_utilization": float(resource[8]) if resource[8] else 0
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== RECOMMENDATIONS ENDPOINTS ==========

@app.get("/api/recommendations")
async def get_all_recommendations(limit: int = 100):
    """Get all recommendations"""
    try:
        query = """
        SELECT 
            id, resource_id, recommendation_type, description,
            current_monthly_cost, optimized_monthly_cost,
            monthly_savings, annual_savings, risk_level,
            implementation_effort, applied
        FROM cost_recommendations
        WHERE applied = FALSE
        ORDER BY annual_savings DESC
        LIMIT %s
        """
        
        db.cursor.execute(query, (limit,))
        results = db.cursor.fetchall()
        
        recs = []
        for result in results:
            recs.append({
                "id": result[0],
                "resource_id": result[1],
                "recommendation_type": result[2],
                "description": result[3],
                "current_monthly_cost": float(result[4]) if result[4] else 0,
                "optimized_monthly_cost": float(result[5]) if result[5] else 0,
                "monthly_savings": float(result[6]) if result[6] else 0,
                "annual_savings": float(result[7]) if result[7] else 0,
                "risk_level": result[8],
                "implementation_effort": result[9],
                "applied": result[10]
            })
        
        return recs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recommendations/resource/{resource_id}")
async def get_recommendations_for_resource(resource_id: str):
    """Get recommendations for a specific resource"""
    try:
        query = """
        SELECT 
            id, resource_id, recommendation_type, description,
            monthly_savings, annual_savings, risk_level
        FROM cost_recommendations
        WHERE resource_id = %s AND applied = FALSE
        """
        
        db.cursor.execute(query, (resource_id,))
        results = db.cursor.fetchall()
        
        recs = []
        for result in results:
            recs.append({
                "id": result[0],
                "resource_id": result[1],
                "recommendation_type": result[2],
                "description": result[3],
                "monthly_savings": float(result[4]) if result[4] else 0,
                "annual_savings": float(result[5]) if result[5] else 0,
                "risk_level": result[6]
            })
        
        return recs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== STATS ENDPOINTS ==========

@app.get("/api/stats/resources")
async def get_resource_stats():
    """Get resource count by type"""
    try:
        stats = db.count_resources()
        
        result = []
        for stat in stats:
            result.append({
                "type": stat[0],
                "count": stat[1]
            })
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats/savings")
async def get_savings_stats():
    """Get total savings potential"""
    try:
        query = """
        SELECT 
            COUNT(*) as total_recommendations,
            SUM(monthly_savings) as total_monthly_savings,
            SUM(annual_savings) as total_annual_savings,
            COUNT(CASE WHEN risk_level = 'LOW' THEN 1 END) as low_risk,
            COUNT(CASE WHEN risk_level = 'MEDIUM' THEN 1 END) as medium_risk,
            COUNT(CASE WHEN risk_level = 'HIGH' THEN 1 END) as high_risk
        FROM cost_recommendations
        WHERE applied = FALSE
        """
        
        db.cursor.execute(query)
        result = db.cursor.fetchone()
        
        return {
            "total_recommendations": result[0],
            "total_monthly_savings": float(result[1]) if result[1] else 0,
            "total_annual_savings": float(result[2]) if result[2] else 0,
            "low_risk_count": result[3],
            "medium_risk_count": result[4],
            "high_risk_count": result[5]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)