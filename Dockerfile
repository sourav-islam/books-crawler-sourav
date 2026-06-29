FROM python:3.11-slim

# Install compilation prerequisites and curl for API checking
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install standard dependencies
RUN pip install --no-cache-dir scrapy scrapyd scrapyd-client setuptools

# Copy deployment configurations and app source code
COPY scrapyd.conf /etc/scrapyd/scrapyd.conf
COPY . .

EXPOSE 6800

# Start the Scrapyd server daemon inside the container
CMD ["scrapyd"]