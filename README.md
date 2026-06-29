
```markdown
# Books Crawler System

A robust, production-grade Scrapy data pipeline designed to extract, clean, and persist product details dynamically from [Books to Scrape](https://books.toscrape.com/). This system implements stratified random sampling across discovery channels, normalizes unstructured data via custom pipelines, and packages the runtime into a containerized, API-driven Scrapyd deployment environment.

---

## Architecture Diagram

The system decouples data extraction, cleaning, storage, and orchestration into isolated architectural layers:

```text
+-------------------------------------------------------------------------+
|                          Web Target (Target Site)                       |
+-------------------------------------------------------------------------+
                                    |  ▲
             HTML Category Responses |  | HTTP Target Requests
                                    ▼  |
+-------------------------------------------------------------------------+
|                 Scrapy Spider (Dynamic Category Discovery)               |
+-------------------------------------------------------------------------+
                                    |
                        Yields Unprocessed Items
                                    ▼
+-------------------------------------------------------------------------+
|                  Item Pipeline 1: BookCleaningPipeline                  |
|                 (Type Casting, String Normalization, Currency)           |
+-------------------------------------------------------------------------+
                                    |
                         Yields Cleaned Items
                                    ▼
+-------------------------------------------------------------------------+
|                 Item Pipeline 2: SQLitePipeline                         |
|                    (Relational DB Persistent Storage)                   |
+-------------------------------------------------------------------------+
          |                                              |
     Inserts Rows                                   Writes Files
          ▼                                              ▼
+-----------------------+                      +-----------------------+
|  SQLite DB Store      |                      | Concurrent Feeds      |
|  (books_storage.db)   |                      | (JSON, CSV, XML)      |
+-----------------------+                      +-----------------------+

```

---

## Features

* **Dynamic Category Discovery:** Crawls the catalog entry page to automatically map all available category links without hardcoded endpoints.
* **Stratified Random Sampling:** Explores pagination tracks within each individual category to collect the full item catalog footprint, then samples exactly 5 random books per category.
* **XPath Target Extraction:** Employs precise XPath querying to parse complex asynchronous or deep-nested structural targets.
* **Two-Stage Data Cleaning:** Type-casts monetary strings to floats, strips whitespace mutations, and maps catalog stock indicators to absolute booleans.
* **Relational Persistence:** Automatically configures schemas and performs transactional operations to keep a local SQLite instance up to date.
* **Concurrent Multi-Format Feeds:** Configured to serialize outputs into JSON, CSV, and XML tracking sheets simultaneously.
* **Containerized Orchestration:** Packages the code stack inside a Docker image running a standalone Scrapyd server daemon for remote API control.

---

## Tech Stack

* **Language:** Python 3.11
* **Scraping Framework:** Scrapy 2.11+
* **Orchestration Daemon:** Scrapyd 1.4.3
* **Deployment Client:** scrapyd-client 1.2.3
* **Database Engine:** SQLite3
* **Containerization Engine:** Docker

---

## Folder Structure

```text
books-crawler-sourav/
├── books_crawler/             # Core Scrapy source code package
│   ├── spiders/               # Spider orchestration cluster
│   │   ├── __init__.py
│   │   └── books.py           # The primary crawling spider engine
│   ├── __init__.py
│   ├── items.py               # Document schema structure models
│   ├── middlewares.py         # Request/Response processing hooks
│   ├── pipelines.py           # Sanitization and Database ingestion modules
│   └── settings.py            # Global crawler feature flags & configuration
├── Dockerfile                 # Multi-stage image build layers
├── scrapyd.conf               # Scrapyd engine access control config
├── scrapy.cfg                 # Framework entry and deployment target profile
└── requirements.txt           # Verified environment dependencies catalog

```

---

## Installation Guide & Environment Setup

Follow these steps to set up the runtime environment natively on your machine:

### Prerequisites

* Python 3.11 or higher installed.
* Virtualenv toolkit enabled.

### Steps

1. Clone the project repository and navigate into the root directory:
```bash
cd books-crawler-sourav

```


2. Create and activate an isolated Python virtual environment:
```bash
# Windows (Git Bash/Mingw)
python -m venv venv
source venv/Scripts/activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate

```


3. Install all required framework components using `requirements.txt`:
```bash
pip install -r requirements.txt

```



---

## Running the Spider Natively

If you want to run the spider directly in your terminal without using Docker or Scrapyd, run the following command from the folder containing `scrapy.cfg`:

```bash
scrapy crawl books

```

To suppress verbose debugging logs and focus strictly on your custom extraction logs, run:

```bash
scrapy crawl books --loglevel=INFO

```

---

## Database Configuration

The project integrates with SQLite out of the box. Database parameters are declared inside `books_crawler/settings.py`:

```python
SQLITE_DB_NAME = "books_storage.db"

```

### Table Schema Details

When the spider starts, the `SQLitePipeline` automatically builds a table named `books` if it does not already exist:

* `id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
* `title`: `TEXT`
* `price`: `REAL` (Float format representing numerical pounds value)
* `availability`: `INTEGER` (Stored as `1` for In Stock, or `0` for Out of Stock)
* `product_url`: `TEXT UNIQUE` (Enforces constraint to avoid duplicate extraction records)
* `image_url`: `TEXT`
* `category`: `TEXT`

---

## Output Format Description

When executed, the system writes data to three concurrent data stores structured in the root folder directory:

### 1. JSON Feed (`books.json`)

Formatted with 4-space indentations for readability.

```json
[
    {
        "title": "A Light in the Attic",
        "price": 51.77,
        "availability": true,
        "product_url": "[https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html](https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html)",
        "image_url": "[https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg](https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg)",
        "category": "Poetry"
    }
]

```

### 2. CSV Feed (`books.csv`)

Standard comma-separated table layout with system header designations.

```csv
title,price,availability,product_url,image_url,category
A Light in the Attic,51.77,True,[https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html,https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg,Poetry](https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html,https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg,Poetry)

```

### 3. XML Feed (`books.xml`)

Standard extensible markup tag representation structure.

```xml
<?xml version="1.0" encoding="utf-8"?>
<items>
  <item>
    <title>A Light in the Attic</title>
    <price>51.77</price>
    <availability>True</availability>
    <product_url>[https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html](https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html)</product_url>
    <image_url>[https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg](https://books.toscrape.com/media/cache/2c/da/2cdad67c44b002e7ead018a477d7026a.jpg)</image_url>
    <category>Poetry</category>
  </item>
</items>

```

---

## Docker Setup & Scrapyd Deployment Guide

To deploy the system as a distributed background API worker, use the integrated container configuration.

### 1. Build and Run the Docker Container

Run these commands from the root directory to build the image environment and launch it in detached mode:

```bash
docker build -t books-crawler-system .
docker run -d -p 6800:6800 --name running-scrapyd books-crawler-system

```

### 2. Deploy your Scrapy Project to the Container

With the container active, run `scrapyd-deploy` to package your code layout asset into an engine egg file and upload it to the server:

```bash
scrapyd-deploy

```

### 3. Programmatically Trigger a Crawl Job via API

Send an HTTP POST command via `curl` to instruct Scrapyd to execute the web scraper:

```bash
curl http://localhost:6800/schedule.json -d project=books_crawler -d spider=books

```

The endpoint will instantly return a runtime response tracking code:

```json
{"jobid": "06699934724e11f19c7a82293f1f1293", "status": "ok", "node_name": "8d98735f4b97"}

```

### 4. Monitor Jobs & Server Status

Open your browser and navigate to `http://localhost:6800/` to monitor tasks, review log output records, or manage active execution queues visually.

---

## Design Decisions

* **Scrapy Meta Passing (`meta={...}`)**: Used to pass the collected URLs list between different pages during pagination. This keeps all crawled endpoints organized by category before running the random selection.
* **Pipeline Execution Priority Assignment (`300` vs `800`)**: The data cleaning pipeline is set to priority `300` (runs early), while the database ingestion module is set to priority `800` (runs late). This ensures that only fully cleaned and correctly type-casted items reach the database insertion stage.
* **Docker Port Mapping (`6800:6800`)**: Standard Scrapyd network communication ports are exposed explicitly, allowing your local host environment to communicate seamlessly with the isolated application container.

---

## Known Limitations

* **In-Memory URL Buffering:** The spider buffers all matching category product URLs in memory before sampling down to 5 items. For extremely large websites (with millions of items per category), this approach could cause memory issues and would require a database-backed filtering layer.
* **Local Storage Lock:** Because SQLite works by locking its database file during write operations, running multiple concurrent crawlers writing to the exact same file can occasionally cause connection lock conflicts. For larger multi-spider setups, swap the SQLite backend out for a standalone database engine like PostgreSQL.
