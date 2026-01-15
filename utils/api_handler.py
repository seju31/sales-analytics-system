import requests

BASE_URL = "https://dummyjson.com/products"


# -------------------------------------------------
# Task 3.1(a): Fetch all products
# -------------------------------------------------
def fetch_all_products():
    """
    Fetches all products from DummyJSON API
    """
    try:
        response = requests.get(f"{BASE_URL}?limit=100", timeout=10)
        response.raise_for_status()

        data = response.json()
        products = data.get("products", [])

        print("API fetch successful. Products fetched:", len(products))
        return products

    except Exception as e:
        print("API fetch failed:", e)
        return []


# -------------------------------------------------
# Task 3.1(b): Create product mapping
# -------------------------------------------------
def create_product_mapping(api_products):
    """
    Creates mapping of product IDs to product info
    """
    mapping = {}

    for product in api_products:
        try:
            pid = product.get("id")
            mapping[pid] = {
                "title": product.get("title"),
                "category": product.get("category"),
                "brand": product.get("brand"),
                "rating": product.get("rating")
            }
        except:
            continue

    return mapping


# -------------------------------------------------
# Task 3.2: Enrich sales data
# -------------------------------------------------
def enrich_sales_data(transactions, product_mapping):
    enriched = []

    for tx in transactions:
        new_tx = tx.copy()

        try:
            numeric_id = int(tx["ProductID"].replace("P", ""))
            api_product = product_mapping.get(numeric_id)

            if api_product:
                new_tx["API_Category"] = api_product["category"]
                new_tx["API_Brand"] = api_product["brand"]
                new_tx["API_Rating"] = api_product["rating"]
                new_tx["API_Match"] = True
            else:
                new_tx["API_Category"] = None
                new_tx["API_Brand"] = None
                new_tx["API_Rating"] = None
                new_tx["API_Match"] = False

        except:
            new_tx["API_Category"] = None
            new_tx["API_Brand"] = None
            new_tx["API_Rating"] = None
            new_tx["API_Match"] = False

        enriched.append
