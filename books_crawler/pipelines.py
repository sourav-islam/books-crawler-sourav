# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import sqlite3
from scrapy.exceptions import DropItem


class BookCleaningPipeline:
    """
    Cleanses, normalizes, and transforms raw scraped strings into explicit data types.
    """
    def process_item(self, item, spider):
        # 1. Remove leading/trailing whitespaces from string values
        if item.get("title"):
            item["title"] = item["title"].strip()
        if item.get("category"):
            item["category"] = item["category"].strip()

        # 2. Process and clean the price field
        if item.get("price"):
            # Remove currency symbols (like £) and whitespace
            cleaned_price = item["price"].replace("£", "").strip()
            try:
                item["price"] = float(cleaned_price)
            except ValueError:
                spider.logger.error(f"Failed to convert price to float: {item['price']}")
                item["price"] = 0.0
        else:
            item["price"] = 0.0

        # 3. Normalize availability status to boolean
        if item.get("availability"):
            status_text = item["availability"].lower()
            if "in stock" in status_text:
                item["availability"] = True
            else:
                item["availability"] = False
        else:
            item["availability"] = False

        # Return the item so it can be passed to the next pipeline in sequence
        return item
    

    

class SQLitePipeline:
    """
    Manages database connection lifecycle and inserts items into an SQLite database.
    """
    def __init__(self, db_name):
        self.db_name = db_name
        self.connection = None
        self.cursor = None

    @classmethod
    def from_crawler(cls, crawler):
        """
        Scrapy dependency injection: pulls settings dynamically from settings.py.
        """
        return cls(
            db_name=crawler.settings.get("SQLITE_DB_NAME", "books_storage.db")
        )

    def open_spider(self, spider):
        """Called automatically when the spider opens."""
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()
        # Initialize table schema
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                price REAL,
                availability INTEGER,
                product_url TEXT UNIQUE,
                image_url TEXT,
                category TEXT
            )
        """)
        self.connection.commit()

    def close_spider(self, spider):
        """Called automatically when the spider finishes."""
        if self.connection:
            self.connection.commit()
            self.connection.close()

    def process_item(self, item, spider):
        """Inserts clean records into the database."""
        query = """
            INSERT OR REPLACE INTO books (title, price, availability, product_url, image_url, category)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        parameters = (
            item["title"],
            item["price"],
            int(item["availability"]),  # Store boolean True/False as 1/0
            item["product_url"],
            item["image_url"],
            item["category"]
        )
        try:
            self.cursor.execute(query, parameters)
        except sqlite3.Error as e:
            spider.logger.error(f"Database insertion failed: {e}")
            
        return item