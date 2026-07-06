"""
Week 2: Cost Calculation + Recommendations
- Fetch CloudWatch metrics
- Calculate costs
- Generate recommendations
"""

from app.services.recommendation import RecommendationEngine


def main():
    """Week 2 main workflow"""
    print("\n" + "=" * 60)
    print("WEEK 2: COST ANALYSIS & RECOMMENDATIONS")
    print("=" * 60)

    print("\nGenerating cost recommendations...")
    engine = RecommendationEngine()
    results = engine.generate_all_recommendations()

    print("\nWeek 2 completed!")
    return results


if __name__ == "__main__":
    main()
