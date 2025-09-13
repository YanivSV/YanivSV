# Walmart Product Scraper

This project contains a Python script to scrape product information from a Walmart Mexico category page and display it on a simple web page.

## The Challenge

Walmart's website uses advanced bot detection that prevents standard scraping tools like `curl` from accessing the raw HTML. The scraping script in this project is therefore designed to parse the text-only output from more sophisticated browsing tools.

## How to Use

The process is a bit manual due to the scraping limitations, but it works reliably.

**Step 1: Get the Live Page Data**

You need to get the text-based content of the Walmart page you want to scrape.

For example, to get data for the "Muñecas y Accesorios" category, you would need to save the output of a text-based web view of the following URL to a file named `walmart_data.txt`:

`https://super.walmart.com.mx/content/jugueteria-y-deportes/munecas-y-accesorios/3710018_3710020`

**Step 2: Run the Scraper**

Once you have the `walmart_data.txt` file in the same directory, run the Python script:

```bash
python3 scraper.py walmart_data.txt
```

The script will parse the data, and if successful, it will create a file named `walmart_products.html`.

**Step 3: View the Results**

To see the generated web page, you can start a simple web server in the same directory:

```bash
python3 -m http.server 8000
```

Then, open your web browser and navigate to:

`http://localhost:8000/walmart_products.html`
