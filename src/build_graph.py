"""
Database building functions for the knowledge graph.
"""
import json
import os


def import_books(driver):
    """
    Import books from a JSON file into the Neo4j knowledge graph.
    Prompts user for the path to the JSON file.

    Args:
        driver: Neo4j driver instance
    """
    print("\n" + "="*80)
    print("BUILD THE KNOWLEDGE GRAPH")
    print("="*80)

    json_file_path = input("\nEnter the path to the JSON file (e.g., book_details.json): ").strip()

    if not json_file_path:
        print("File path cannot be empty. Please try again.")
        return

    # Check if file exists
    if not os.path.exists(json_file_path):
        print(f"Error: File '{json_file_path}' not found.")
        return

    try:
        print(f"\nLoading data from '{json_file_path}'...")
        with open(json_file_path, "r", encoding="utf-8") as file:
            books = json.load(file)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in '{json_file_path}'.")
        return
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    if "books" not in books:
        print("Error: JSON file must contain a 'books' key.")
        return

    print(f"Found {len(books['books'])} books to import...")

    try:
        with driver.session() as session:
            # Create constraints for uniqueness
            print("Creating database constraints...")
            session.run("""
            CREATE CONSTRAINT IF NOT EXISTS
            FOR (b:Book) REQUIRE b.url IS UNIQUE
            """)
            session.run("""
            CREATE CONSTRAINT IF NOT EXISTS
            FOR (a:Author) REQUIRE a.name IS UNIQUE
            """)

            # Insert data into graph
            print("Importing books into the knowledge graph...")
            for idx, book in enumerate(books["books"], 1):
                author = book.get("author")
                if not author:
                    author = "Unknown"
                session.run("""
                    MERGE (b:Book {url: $url})
                    SET b.title = $title,
                        b.subtitle = $subtitle,
                        b.price = $price

                    MERGE (a:Author {name: $author})
                    MERGE (a)-[:WROTE]->(b)
                """, {
                    "url": book["url"],
                    "title": book["title"],
                    "subtitle": book.get("subtitle", ""),
                    "price": book.get("price", ""),
                    "author": author
                })
                if idx % 100 == 0:
                    print(f"  Processed {idx}/{len(books['books'])} books...")

        print(f"\n{'='*80}")
        print(f"✓ Import Complete! {len(books['books'])} books successfully imported.")
        print(f"{'='*80}\n")
    except Exception as e:
        print(f"Error during import: {e}")
