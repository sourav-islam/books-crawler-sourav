import random
import scrapy
from books_crawler.items import BookItem

class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/index.html"]

    def parse(self, response):
        """
        Discover categories dynamically.
        """
        category_links = response.css(".side_categories .nav-list > li > ul > li > a")
        for link in category_links:
            category_name = link.css("::text").get().strip()
            category_relative_url = link.css("::attr(href)").get()
            category_absolute_url = response.urljoin(category_relative_url)
            
            # Trigger a request to the category page, initializing an empty collection list
            yield scrapy.Request(
                url=category_absolute_url,
                callback=self.parse_category,
                meta={"category_name": category_name, "collected_book_urls": []}
            )

    def parse_category(self, response):
        """
        Collect all item URLs across all pagination pages, 
        then sample exactly 5 random books once pagination ends.
        """
        category_name = response.meta["category_name"]
        collected_book_urls = response.meta["collected_book_urls"]

        # 1. Extract book links on the current page
        book_links = response.css("article.product_pod h3 a::attr(href)").getall()
        for href in book_links:
            collected_book_urls.append(response.urljoin(href))

        # 2. Check for a "Next" page button to keep crawling this category
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield scrapy.Request(
                url=response.urljoin(next_page),
                callback=self.parse_category,
                meta={"category_name": category_name, "collected_book_urls": collected_book_urls}
            )
        else:
            # 3. No more pages left. Perform stratified random sampling of 5 books.
            total_discovered = len(collected_book_urls)
            sample_size = min(5, total_discovered)
            sampled_urls = random.sample(collected_book_urls, sample_size)
            
            self.logger.info(f"Category '{category_name}' has {total_discovered} books. Sampled: {len(sampled_urls)}")

            # 4. Request each sampled book's detail page
            for book_url in sampled_urls:
                yield scrapy.Request(
                    url=book_url,
                    callback=self.parse_book_details,
                    meta={"category_name": category_name}
                )

    def parse_book_details(self, response):
        """
        Extract raw structural fields from the book detail page 
        utilizing explicit XPath selectors and populate the BookItem container.
        """
        category_name = response.meta["category_name"]
        
        # 1. Extract fields using absolute or relative XPath syntax
        title = response.xpath("//div[contains(@class, 'product_main')]/h1/text()").get()
        price_raw = response.xpath("//p[contains(@class, 'price_color')]/text()").get()
        
        # 2. Extract all text fragments inside the availability paragraph node
        availability_raw = response.xpath("//p[contains(@class, 'availability')]//text()").getall()
        availability_text = " ".join([text.strip() for text in availability_raw if text.strip()])
        
        # 3. Target the image source path attribute
        relative_image_url = response.xpath("//div[@id='product_gallery']//div[contains(@class, 'active')]/img/@src").get()
        clean_img_path = relative_image_url.replace("../", "") if relative_image_url else ""
        image_url = response.urljoin("/" + clean_img_path)

        # 4. Populate our verified data container item
        item = BookItem()
        item["title"] = title
        item["price"] = price_raw
        item["availability"] = availability_text
        item["product_url"] = response.url
        item["image_url"] = image_url
        item["category"] = category_name

        yield item