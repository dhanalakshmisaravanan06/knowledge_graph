"""
Search and display functions for the knowledge graph.
"""


def find_books_by_author(driver, author_name):
    """
    Find all books written by a specific author.

    Args:
        driver: Neo4j driver instance
        author_name (str): The name of the author to search for

    Returns:
        list: List of dictionaries containing book information (title, url, price)
    """
    query = """
    MATCH (a:Author {name: $authorName})-[:WROTE]->(b:Book)
    RETURN b.title AS title, b.url AS url, b.price AS price
    """
    with driver.session() as session:
        result = session.run(query, authorName=author_name)
        return [dict(record) for record in result]


def find_related_books_for_book(driver, book_title):
    """
    Find all books by authors who have written a specific book.

    Args:
        driver: Neo4j driver instance
        book_title (str): The title of the book to search for

    Returns:
        list: List of dictionaries containing author and related book information
    """
    query = """
    MATCH (b:Book {title: $bookTitle})<-[:WROTE]-(a:Author)
    MATCH (a)-[:WROTE]->(other:Book)
    RETURN a.name AS author, other.title AS relatedBook
    """
    with driver.session() as session:
        result = session.run(query, bookTitle=book_title)
        return [dict(record) for record in result]


def display_books(books, author_name):
    """
    Display books in a formatted manner.

    Args:
        books (list): List of book dictionaries to display
        author_name (str): The author's name for context in the output
    """
    if books:
        print(f"\n{'='*80}")
        print(f"Books by {author_name}:")
        print(f"{'='*80}")
        for idx, book in enumerate(books, 1):
            print(f"\n{idx}. Title: {book['title']}")
            print(f"   Price: {book['price']}")
            print(f"   URL: {book['url']}")
        print(f"\n{'='*80}\n")
    else:
        print(f"\nNo books found for author: {author_name}\n")


def display_related_books(related_books, book_title):
    """
    Display related books by authors in a formatted manner.

    Args:
        related_books (list): List of related book dictionaries to display
        book_title (str): The original book title for context in the output
    """
    if related_books:
        print(f"\n{'='*80}")
        print(f"Books related to '{book_title}':")
        print(f"(Books by authors who wrote '{book_title}')")
        print(f"{'='*80}")
        for idx, book in enumerate(related_books, 1):
            print(f"\n{idx}. Title: {book['relatedBook']}")
            print(f"   Author: {book['author']}")
        print(f"\n{'='*80}\n")
    else:
        print(f"\nNo related books found for '{book_title}'.\n")


def search_books(driver):
    """
    Search for books by author with proper user interaction and display.

    Args:
        driver: Neo4j driver instance
    """
    print("\n" + "="*80)
    print("SEARCH FOR BOOKS BY AUTHOR")
    print("="*80)

    author_name = input("\nEnter the author's name: ").strip()

    if not author_name:
        print("Author name cannot be empty. Please try again.")
        return

    print(f"\nSearching for books by '{author_name}'...")
    books = find_books_by_author(driver, author_name)
    display_books(books, author_name)


def search_related_books(driver):
    """
    Search for books related to a specific book title with proper user interaction and display.

    Args:
        driver: Neo4j driver instance
    """
    print("\n" + "="*80)
    print("SEARCH FOR BOOKS RELATED TO A BOOK")
    print("="*80)

    book_title = input("\nEnter the book title: ").strip()

    if not book_title:
        print("Book title cannot be empty. Please try again.")
        return

    print(f"\nSearching for books related to '{book_title}'...")
    related_books = find_related_books_for_book(driver, book_title)
    display_related_books(related_books, book_title)
