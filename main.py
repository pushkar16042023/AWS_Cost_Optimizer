from app.services.aws_crawler import AWSCrawler


def main():
    """Main entry point — crawl AWS resources into the database."""
    crawler = AWSCrawler()
    results = crawler.crawl_all()
    print("\nCrawl completed successfully!")
    return results


if __name__ == "__main__":
    main()
