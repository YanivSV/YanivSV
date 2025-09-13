import re

def parse_single_product(product_lines, references):
    """Parses a list of lines belonging to a single product."""
    if not product_lines:
        return None

    # The first line should contain the product's main reference ID
    # e.g., * [17]
    first_line = product_lines[0]
    product_ref_match = re.search(r'\[(\d+)\]', first_line)
    if not product_ref_match:
        return None

    # The image URL is consistently in the next reference number
    product_ref_num = int(product_ref_match.group(1))
    image_ref_id = f"[{product_ref_num + 1}]"
    image_url = references.get(image_ref_id, '')

    # The product name is usually the first non-empty line after the ref line
    name = ''
    for line in product_lines[1:]:
        if line:
            name = line
            break

    # The price is the first line that starts with a '$'
    price = 'N/A'
    for line in product_lines:
        if line.startswith('$'):
            price = line
            break

    if name and price != 'N/A':
        # Final check for a valid image URL
        if not any(ext in image_url for ext in ['.jpg', '.jpeg', '.png']):
            image_url = '' # Discard if it's not a direct image link
        return {'name': name, 'price': price, 'imageUrl': image_url}

    return None

def parse_walmart_data(file_path):
    """
    Parses the text data from view_text_website to extract product info.
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Parse the references section to get a map of [number] -> URL
    references = {}
    try:
        ref_content = content.split('Visible links:')[1]
        for match in re.finditer(r'^\s*(\d+)\.\s+(https?://.*)', ref_content, re.MULTILINE):
            ref_id = f"[{match.group(1)}]"
            url = match.group(2).strip()
            references[ref_id] = url
    except IndexError:
        print("Warning: Could not find 'Visible links:' section.")
        return []

    # 2. Iterate through lines to find and parse product blocks
    products = []
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_product_lines = []
    in_product_section = False
    for line in lines:
        stripped_line = line.strip()

        # Define start and stop markers for the product listings
        if 'Casitas y Accesorios' in stripped_line:
            in_product_section = True
        if 'Queremos mejorar para ti' in stripped_line:
            in_product_section = False
            break

        if not in_product_section:
            continue

        # A line starting with '* [' indicates a new product
        if stripped_line.startswith('* ['):
            # If we have lines for a previous product, parse them now
            if current_product_lines:
                product = parse_single_product(current_product_lines, references)
                if product:
                    products.append(product)
            # Start a new list for the current product
            current_product_lines = [stripped_line]
        elif current_product_lines:
            # Add line to the current product block if it's not empty
            if stripped_line:
                current_product_lines.append(stripped_line)

    # Don't forget to parse the very last product in the file
    if current_product_lines:
        product = parse_single_product(current_product_lines, references)
        if product:
            products.append(product)

    return products


def generate_product_html(product):
    """Generates an HTML block for a single product."""
    name = product.get('name', 'No Name')
    price = product.get('price', 'No Price')
    image_url = product.get('imageUrl', '')

    if name == 'No Name' or price == 'No Price':
        return ""

    return f"""
    <div class="product">
        <img src="{image_url}" alt="{name}" loading="lazy">
        <div class="product-name">{name}</div>
        <div class="product-price">{price}</div>
    </div>
    """

import sys

def main():
    """Main function to scrape data and generate the HTML page."""
    if len(sys.argv) < 2:
        print("Usage: python scraper.py <path_to_data_file>")
        sys.exit(1)

    input_file = sys.argv[1]
    print(f"Parsing Walmart data from {input_file}...")
    products = parse_walmart_data(input_file)

    if not products:
        print("No products found. Exiting.")
        return

    print(f"Found {len(products)} products. Generating HTML...")
    products_html = "".join([generate_product_html(p) for p in products])

    print("Creating final HTML page...")
    with open('index.html', 'r', encoding='utf-8') as f:
        template = f.read()

    final_html = template.replace('<!-- PRODUCTS_PLACEHOLDER -->', products_html)

    with open('walmart_products.html', 'w', encoding='utf-8') as f:
        f.write(final_html)

    print("Page 'walmart_products.html' created successfully.")

if __name__ == "__main__":
    main()
