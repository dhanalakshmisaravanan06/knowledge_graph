# Amazon Book Knowledge Graph

A comprehensive web scraping and knowledge graph system that extracts book data from Amazon India and builds an intelligent relationship network using Neo4j. Query, analyze, and discover connections between books and authors.

## Overview

This project demonstrates a complete pipeline for:
1. **Web Scraping**: Automatically extract book metadata from Amazon India using Playwright
2. **Data Persistence**: Store scraped data in JSON for reliability and portability
3. **Knowledge Graph Construction**: Transform flat data into a graph database (Neo4j) with relationships
4. **Intelligent Querying**: Find books by author, discover author connections, and analyze the book ecosystem

![alt text](image.png)

## Features

✅ **Multi-page scraping**: Scrapes book URLs from up to 20 pages of Amazon search results
✅ **Pagination automation**: Automatically clicks the "Next" button to navigate through pages
✅ **Book details extraction**: Extracts comprehensive information from each book:
  - Title and Subtitle
  - Author
  - Description
  - Price
  - Reading Age
✅ **Real-time JSON saving**: Saves URLs and details to JSON files immediately after collection
✅ **Knowledge Graph Database**: Imports data into Neo4j for relationship-based queries
✅ **Author-Book Relationships**: Automatically links authors to their books with graph relationships
✅ **Intelligent Search**: Find books by author and discover related works
✅ **Comprehensive logging**: Detailed logs saved to `scraper.log` and console output
✅ **Error handling**: Graceful error handling with detailed error messages
✅ **Respectful scraping**: Includes delays between requests to avoid overloading the server

## Knowledge Graph Architecture

### Data Model

The knowledge graph represents books and authors as interconnected nodes with relationships:

```
┌─────────────────────────────────────────────────┐
│                  Knowledge Graph                │
├─────────────────────────────────────────────────┤
│                                                 │
│  [Author]                    [Author]           │
│    │ \                        / │               │
│    │  \_____ WROTE _________/  │               │
│    │        \     /           │               │
│    └─────────[Book]───────────┘               │
│              │                                 │
│              └─[Book Properties]              │
│                 - Title                       │
│                 - URL                         │
│                 - Price                       │
│                 - Subtitle                    │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Nodes

1. **Book Node**
   - Properties: `url`, `title`, `subtitle`, `price`
   - Uniqueness: Constraint on `url` to prevent duplicates
   - Relationships: Connected to Author via `WROTE` relationship

2. **Author Node**
   - Properties: `name`
   - Uniqueness: Constraint on `name` to prevent duplicates
   - Relationships: Connected to Books via `WROTE` relationship (reversed)

### Relationships

- **WROTE**: Links an Author to Books they authored
  - Direction: Author → Book
  - Type: One-to-Many (one author can write multiple books)

### Query Examples

**Find all books by an author:**
```cypher
MATCH (author:Author {name: "Joseph Nguyen"})-[:WROTE]->(book:Book)
RETURN book.title, book.price, book.url
```

**Find other works by authors of a specific book:**
```cypher
MATCH (book:Book {title: "Book Title"})<-[:WROTE]-(author:Author)-[:WROTE]->(relatedBook:Book)
WHERE relatedBook.url != book.url
RETURN DISTINCT relatedBook.title, relatedBook.price
```

**Count books per author:**
```cypher
MATCH (author:Author)-[:WROTE]->(book:Book)
RETURN author.name, COUNT(book) as book_count
ORDER BY book_count DESC
```

### Graph Visualization

Once you've built the knowledge graph in Neo4j, you can visualize the entire network in Neo4j Browser:

**What You'll See:**
- **Cyan/Light Blue Nodes**: Author nodes forming clusters around their books
- **Purple/Magenta Nodes**: Book nodes connected by WROTE relationships
- **Node Clusters**: Authors with more books form denser clusters
- **Network Pattern**: The visualization shows the interconnected nature of the book ecosystem

**Visualization Example:**

The graph below shows a typical knowledge graph with 291 books and ~150 authors:

```
         Author Clusters
         (Cyan Nodes)
              ↓
    ╔═════════════════════════╗
    ║   Knowledge Graph       ║
    ║   Visualization in      ║
    ║   Neo4j Browser         ║
    ║                         ║
    ║  ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌   ║
    ║ ◌ ◯ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ║
    ║◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌◌║
    ║ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ║
    ║  ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌   ║
    ║     Book Nodes          ║
    ║    (Purple Nodes)       ║
    ╚═════════════════════════╝
           ↓
    Connected by WROTE
    relationships
```

**How to View:**

1. After building the graph, go to Neo4j Browser
2. Run this query to visualize the entire graph:
   ```cypher
   MATCH (a:Author)-[r:WROTE]->(b:Book)
   RETURN a, r, b
   LIMIT 100
   ```
3. Click the **Graph** tab to see the visual representation
4. Drag nodes to reorganize, click nodes to inspect properties
5. Use the visualization controls in the browser for zoom and pan

**Browser URLs:**
- **Neo4j Aura**: https://console.neo4j.io/
- **Local Neo4j**: http://localhost:7474/browser/

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

Or install all browsers:

```bash
playwright install
```

### 3. Setup Neo4j Knowledge Graph

This project uses **Neo4j Aura** (cloud-hosted) or a local Neo4j instance.

#### Option A: Using Neo4j Aura (Cloud)

1. Create a free account at [Neo4j Aura](https://neo4j.com/cloud/platform/aura-graph-database/)
2. Create a new AuraDB instance
3. Get your connection credentials (URI, Username, Password, Database name)

#### Option B: Using Local Neo4j

```bash
# Docker installation (recommended)
docker run -p 7687:7687 -p 7474:7474 -e NEO4J_AUTH=neo4j/password neo4j:latest
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then edit `.env` with your Neo4j credentials:

```env
NEO4J_URI=neo4j+s://your-instance-id.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your-secure-password
NEO4J_DATABASE=neo4j
```

## Usage

### Complete Workflow

Run the interactive menu to manage the entire pipeline:

```bash
python main.py
```

### Interactive Menu Options

```
╔════════════════════════════════════════════════════════════╗
║          Amazon Book Knowledge Graph - Main Menu           ║
╚════════════════════════════════════════════════════════════╝

1. Scrape Books from Amazon
2. Build Knowledge Graph (Import to Neo4j)
3. Search Books by Author
4. Search Related Books
5. Exit
```

#### Option 1: Scrape Books from Amazon
- Scrapes book URLs and detailed metadata from Amazon India
- Saves data to `book_urls.json` and `book_details.json`
- Includes real-time progress logging
- Extractable data: Title, Author, Price, Description, Reading Age

#### Option 2: Build Knowledge Graph
- Imports JSON data into Neo4j
- Creates Book and Author nodes
- Establishes WROTE relationships
- Sets up uniqueness constraints
- Progress tracked per 100 books imported

#### Option 3: Search Books by Author
- Query the knowledge graph by author name
- Returns all books written by the author
- Displays formatted results with titles and prices

#### Option 4: Search Related Books
- Find books by a specific title
- Discovers other works by the same author(s)
- Useful for finding author catalogs

### Basic Usage (Default 20 pages)

```bash
python scrape.py
```

### Modify Number of Pages

Edit the `scrape.py` file and change the `num_pages` parameter in the `main()` function:

```python
async def main():
    scraper = AmazonBookScraper()
    await scraper.run(num_pages=20)  # Change 20 to desired number
```

## Output Files

### 1. `book_urls.json`
Contains all extracted book URLs from the search results:

```json
{
  "timestamp": "2025-11-22T10:30:45.123456",
  "total_urls": 250,
  "urls": [
    "https://www.amazon.in/Dont-Believe-Everything-You-Think/dp/935543135X/...",
    "https://www.amazon.in/...",
    ...
  ]
}
```

### 2. `book_details.json`
Contains detailed information for each book:

```json
{
  "timestamp": "2025-11-22T10:35:20.456789",
  "total_books": 250,
  "books": [
    {
      "url": "https://www.amazon.in/...",
      "title": "Don't Believe Everything You Think (English)",
      "subtitle": "Paperback – 25 November 2022",
      "author": "Joseph Nguyen",
      "description": "Discover how to conquer anxiety...",
      "price": "₹184.00 with 38 percent savings",
      "reading_age": "12 years and up",
      "scraped_at": "2025-11-22T10:35:20.456789"
    },
    ...
  ]
}
```

### 3. `scraper.log`
Detailed log file with timestamps and status information:

```
2025-11-22 10:30:45,123 - INFO - ================================================================================
2025-11-22 10:30:45,123 - INFO - Starting Amazon Book Scraper
2025-11-22 10:30:45,123 - INFO - ================================================================================
2025-11-22 10:30:45,234 - INFO - Browser launched successfully
2025-11-22 10:30:46,456 - INFO - Starting to scrape book URLs from 20 pages
...
```

## System Workflow

### Phase 1: Web Scraping (Automated Data Collection)

```
Amazon.in Search Results
       ↓
   [Playwright]
       ↓
Extract URLs (book_urls.json)
       ↓
   [Playwright]
       ↓
Extract Details (book_details.json)
       ↓
[JSON Files]
```

**Steps:**
1. **Initialize Browser**: Launches Chromium browser with Playwright
2. **Scrape URLs** (Pages 1-20):
   - Navigate to Amazon books search page
   - Extract all book URLs from each page
   - Click "Next" button to move to the next page
   - Save URLs to `book_urls.json` immediately after each page
3. **Scrape Details** (From each URL):
   - Navigate to each book's product page
   - Extract: Title, Subtitle, Author, Description, Price, Reading Age
   - Save details to `book_details.json` immediately after each book
4. **Logging**: Track progress with detailed timestamps and error reporting

### Phase 2: Knowledge Graph Construction (Neo4j Import)

```
book_details.json
       ↓
   [Neo4j Driver]
       ↓
Create/Update Nodes:
  - Book nodes (title, url, price, subtitle)
  - Author nodes (name)
       ↓
Create Relationships:
  - Author -[:WROTE]-> Book
       ↓
Set Constraints:
  - Unique book URL
  - Unique author name
       ↓
[Neo4j Aura Database]
```

**Process:**
- Reads from `book_details.json`
- Creates Book nodes with properties
- Creates Author nodes with properties
- Establishes WROTE relationships
- Ensures data uniqueness with constraints
- Progress tracked per 100 books

### Phase 3: Knowledge Graph Querying (Intelligent Retrieval)

```
User Query (Author or Book Title)
       ↓
   [Cypher Query]
       ↓
[Neo4j Knowledge Graph]
       ↓
Find Relationships & Connected Nodes
       ↓
Format & Display Results
```

**Capabilities:**
- Find all books by an author
- Discover other works by author(s) of a specific book
- Analyze author-book relationships
- Count books per author
- Build reading recommendations

## Key Features Explained

### Real-time Saving
- Book URLs are saved after each page is scraped
- Book details are saved after each product page is processed
- This ensures no data is lost if the script encounters an error mid-execution

### Error Handling
- Handles timeouts gracefully
- Continues to next item if one fails
- Logs all errors with detailed context
- No script crash on individual page/book failures

### Logging
- Simultaneous console and file logging
- Timestamps for all operations
- Progress tracking (e.g., `[5/250]`)
- Clear status messages for debugging

## Customization

### Change Number of Pages

Edit `scrape.py` main() function:

```python
await scraper.run(num_pages=50)  # Scrape 50 pages instead of 20
```

### Change Search URL

Edit the `__init__` method:

```python
self.base_url = "https://www.amazon.in/s?k=fiction"  # Different search query
```

### Modify Selectors

If Amazon changes their HTML structure, update the selectors in the respective scraping methods:

```python
# Example: Update title selector
title_span = page.locator('span#productTitle')  # Change this selector
```

## Troubleshooting

### Issue: "Timeout while waiting for selector"
- **Cause**: Page took too long to load or selector is not present
- **Solution**: Increase timeout value (currently 10000-30000 ms)

### Issue: "No books found on page"
- **Cause**: Amazon changed their HTML structure or selector path
- **Solution**: Inspect the page with browser dev tools and update selectors in the script

### Issue: Browser won't launch
- **Cause**: Chromium not installed
- **Solution**: Run `playwright install chromium`

### Issue: Permission denied
- **Cause**: Script doesn't have execute permission
- **Solution**: Run `chmod +x scrape.py`

## Performance Notes

- Average time per page: 3-5 seconds (including pagination)
- Average time per book detail page: 2-3 seconds
- Total time for 20 pages (≈250 books): 10-15 minutes
- Network and server response times will vary

## Important Notes

⚠️ **Respect Amazon's Terms of Service**: This script is for educational purposes. Always check the website's `robots.txt` and terms of service before scraping.

⚠️ **Rate Limiting**: The script includes respectful delays (1-2 seconds between requests) to avoid overloading the server.

⚠️ **Headless Mode**: The browser runs in headless mode by default. To see the browser in action, change `headless=True` to `headless=False` in the script.

## Technology Stack

### Web Scraping
- **Playwright**: Modern browser automation framework (async/await support)
- **Chromium**: Headless browser for reliable scraping
- **Python asyncio**: Asynchronous I/O for concurrent operations

### Data Storage
- **JSON**: Human-readable format for scraped data
- **Neo4j**: Graph database for relationship-based queries
- **Neo4j Aura**: Cloud-hosted graph database service

### Data Processing
- **python-dotenv**: Environment variable management
- **Python logging**: Comprehensive logging to console and file

## Project Structure

```
knowledge_graph/
├── main.py                  # Interactive CLI menu
├── scrape.py               # Web scraper implementation
├── requirements.txt        # Python dependencies
├── .env                    # Configuration (DO NOT COMMIT)
├── .env.example            # Configuration template
├── .gitignore              # Git ignore patterns
├── README.md               # This file
├── book_urls.json          # Scraped URLs
├── book_details.json       # Scraped book details
├── scraper.log             # Execution logs
└── src/
    ├── __init__.py         # Package initialization
    ├── build_graph.py      # Neo4j import functionality
    └── search_graph.py     # Graph querying
```

## Advanced Usage

### Direct Script Execution

#### Scrape Only (Without Menu)
```python
# In scrape.py, modify the asyncio.run() call
from scrape import AmazonBookScraper

# Create scraper instance
scraper = AmazonBookScraper()

# Scrape with custom page count
asyncio.run(scraper.run(num_pages=50))
```

#### Build Graph Programmatically
```python
from src.build_graph import import_books
from neo4j import GraphDatabase

# Initialize driver
driver = GraphDatabase.driver(
    uri="neo4j+s://your-uri",
    auth=("neo4j", "password")
)

# Import books
import_books(driver)
driver.close()
```

#### Query the Graph
```python
from src.search_graph import search_books
from neo4j import GraphDatabase

driver = GraphDatabase.driver(
    uri="neo4j+s://your-uri",
    auth=("neo4j", "password")
)

# Search by author
results = search_books(driver, "Author Name")
for book in results:
    print(f"{book['title']} - ₹{book['price']}")

driver.close()
```

### Custom Cypher Queries

Access Neo4j Browser to run custom Cypher queries:
- **Neo4j Aura**: https://console.neo4j.io/
- **Local Neo4j**: http://localhost:7474

**Find top 10 most productive authors:**
```cypher
MATCH (a:Author)-[:WROTE]->(b:Book)
RETURN a.name as author, COUNT(b) as books
ORDER BY books DESC
LIMIT 10
```

**Find books priced below ₹200:**
```cypher
MATCH (b:Book)
WHERE b.price CONTAINS "₹" AND toInteger(split(b.price, "₹")[1]) < 200
RETURN b.title, b.price
LIMIT 20
```

## How It Works: Step by Step Example

### 1. Scraping Phase
```
Input: Amazon India book search page
           ↓
       Playwright opens browser
           ↓
       Extracts 20 results per page
       Clicks Next 20 times
           ↓
       For each URL found:
       - Open product page
       - Extract title, author, price
       - Save to JSON
           ↓
Output: 291 books in book_details.json
```

### 2. Graph Building Phase
```
Input: book_details.json (291 books)
           ↓
       For each book:
       - Create Book node
       - Create Author node (if new)
       - Create WROTE relationship
           ↓
Output: Neo4j database with:
        - 291 Book nodes
        - ~150 Author nodes
        - 291 WROTE relationships
```

### 3. Query Phase
```
User Input: "Find books by Joseph Nguyen"
           ↓
       Execute Cypher Query:
       MATCH (a:Author {name: "Joseph Nguyen"})-[:WROTE]->(b:Book)
       RETURN b.title, b.price
           ↓
Output: List of all books by author
```

## Performance Optimization Tips

1. **Batch Imports**: Import 500+ books at once for better Neo4j performance
2. **Index Creation**: Neo4j automatically creates indexes on constraints
3. **Query Optimization**: Use `LIMIT` clause for large result sets
4. **Connection Pooling**: Driver maintains connection pool automatically

## Data Quality Notes

- **Price Format**: Indian Rupees (₹) with discount percentages
- **Author Extraction**: Based on Amazon metadata (may include co-authors separately)
- **Description**: Not currently extracted (technical limitation on Amazon pages)
- **Duplicates**: URLs are unique; author names are normalized

## Future Enhancements

- [ ] Description extraction with improved selectors
- [ ] Support for multiple Amazon regions (US, UK, etc.)
- [ ] Author collaboration network visualization
- [ ] Price trend tracking across scrape runs
- [ ] Reading recommendations based on graph analysis
- [ ] Export graph data to GraphML format
- [ ] Web UI for graph visualization and querying
- [ ] Sentiment analysis on book reviews

## Troubleshooting

### Common Issues

**Issue**: "Connection refused" to Neo4j
- **Solution**: Verify Neo4j instance is running and URI is correct in `.env`

**Issue**: "Timeout waiting for selector"
- **Solution**: Amazon may have changed HTML structure; inspect page and update selectors in `scrape.py`

**Issue**: "No books found" after build
- **Solution**: Verify `book_details.json` exists and contains valid data before importing

**Issue**: Duplicate books in graph
- **Solution**: URL constraint prevents duplicates; re-running import is safe (idempotent)

## License

This project is provided as-is for educational purposes only.

**Disclaimer**: This project is designed for learning and research. Always respect website terms of service and robots.txt when web scraping.
