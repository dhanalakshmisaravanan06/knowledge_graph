import os
from dotenv import load_dotenv
import logging
import asyncio
from neo4j import GraphDatabase
from scrape import AmazonBookScraper
from src.search_graph import search_books, search_related_books
from src.build_graph import import_books

# Load environment variables from .env file
load_dotenv()

# Use credentials from .env
AURA_URI = os.getenv("NEO4J_URI")
AURA_USER = os.getenv("NEO4J_USERNAME")
AURA_PASSWORD = os.getenv("NEO4J_PASSWORD")

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Example log messages
logging.info('Application started.')

# Create driver instance
driver = GraphDatabase.driver(AURA_URI, auth=(AURA_USER, AURA_PASSWORD))


# ==================== Scraping Functions ====================
def scrape_amazon_books():
    """
    Scrape books from Amazon with user-defined number of pages.
    """
    print("\n" + "="*80)
    print("SCRAPE FROM AMAZON")
    print("="*80)

    num_pages_input = input("\nEnter the number of pages to scrape (default: 20): ").strip()

    if not num_pages_input:
        num_pages = 20
    else:
        try:
            num_pages = int(num_pages_input)
            if num_pages <= 0:
                print("Number of pages must be greater than 0. Using default: 20")
                num_pages = 20
        except ValueError:
            print("Invalid input. Using default: 20 pages")
            num_pages = 20

    print(f"\nStarting scraper for {num_pages} pages...")
    print("This may take several minutes. Please be patient.\n")

    try:
        scraper = AmazonBookScraper()
        asyncio.run(scraper.run(num_pages=num_pages))
        print("\n" + "="*80)
        print("✓ Scraping completed successfully!")
        print("="*80 + "\n")
    except Exception as e:
        print(f"\nError during scraping: {e}")
        print("Please check the logs for more details.\n")

def main_menu():
    while True:
        print("\nSelect an option:")
        print("1. Scrape from Amazon")
        print("2. Build the knowledge graph")
        print("3. Search for books by author")
        print("4. Search for books related to a book")
        print("5. Exit")
        choice = input("Choose an option: ")
        if choice == '1':
            scrape_amazon_books()
        elif choice == '2':
            import_books(driver)
        elif choice == '3':
            search_books(driver)
        elif choice == '4':
            search_related_books(driver)
        elif choice == '5':
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main_menu()
