def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    """

    transactions = []

    for line in raw_lines:
        parts = line.split("|")

        # Skip rows with incorrect number of fields
        if len(parts) != 8:
            continue

        transaction_id, date, product_id, product_name, quantity, unit_price, customer_id, region = parts

        # Clean ProductName (remove commas)
        product_name = product_name.replace(",", "")

        try:
            # Remove commas from numeric fields
            quantity = int(quantity.replace(",", ""))
            unit_price = float(unit_price.replace(",", ""))
        except ValueError:
            continue

        transaction = {
            "TransactionID": transaction_id,
            "Date": date,
            "ProductID": product_id,
            "ProductName": product_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Region": region
        }
        transactions.append(transaction)

    return transactions


def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    valid_transactions = []
    invalid_count = 0

    total_input = len(transactions)

    # ---- Validation ----
    for tx in transactions:
        try:
            if (
                tx.get("Quantity") <= 0 or
                tx.get("UnitPrice") <= 0 or
                not tx.get("TransactionID", "").startswith("T") or
                not tx.get("ProductID", "").startswith("P") or
                not tx.get("CustomerID", "").startswith("C")
            ):
                invalid_count += 1
                continue

            valid_transactions.append(tx)

        except:
            invalid_count += 1

    # ---- Display available regions ----
    regions = sorted(set(tx["Region"] for tx in valid_transactions))
    print("Available regions:", regions)

    # ---- Display transaction amount range ----
    amounts = [tx["Quantity"] * tx["UnitPrice"] for tx in valid_transactions]
    if amounts:
        print("Transaction amount range:", min(amounts), "-", max(amounts))
    else:
        print("Transaction amount range: None")

    filtered_by_region = 0
    filtered_by_amount = 0

    # ---- Region filter ----
    if region:
        before = len(valid_transactions)
        valid_transactions = [tx for tx in valid_transactions if tx["Region"] == region]
        filtered_by_region = before - len(valid_transactions)
        print("After region filter:", len(valid_transactions))

    # ---- Amount filters ----
    if min_amount is not None:
        before = len(valid_transactions)
        valid_transactions = [
            tx for tx in valid_transactions
            if (tx["Quantity"] * tx["UnitPrice"]) >= min_amount
        ]
        filtered_by_amount += before - len(valid_transactions)

    if max_amount is not None:
        before = len(valid_transactions)
        valid_transactions = [
            tx for tx in valid_transactions
            if (tx["Quantity"] * tx["UnitPrice"]) <= max_amount
        ]
        filtered_by_amount += before - len(valid_transactions)

    if min_amount is not None or max_amount is not None:
        print("After amount filter:", len(valid_transactions))

    # ---- Summary ----
    filter_summary = {
        "total_input": total_input,
        "invalid": invalid_count,
        "filtered_by_region": filtered_by_region,
        "filtered_by_amount": filtered_by_amount,
        "final_count": len(valid_transactions)
    }

    return valid_transactions, invalid_count, filter_summary

def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions
    """
    total_revenue = 0.0

    for tx in transactions:
        total_revenue += tx["Quantity"] * tx["UnitPrice"]

    return total_revenue

def region_wise_sales(transactions):
    """
    Analyzes sales by region
    """
    region_data = {}
    total_sales_all = 0.0

    # Aggregate data
    for tx in transactions:
        region = tx["Region"]
        amount = tx["Quantity"] * tx["UnitPrice"]
        total_sales_all += amount

        if region not in region_data:
            region_data[region] = {
                "total_sales": 0.0,
                "transaction_count": 0
            }

        region_data[region]["total_sales"] += amount
        region_data[region]["transaction_count"] += 1

    # Calculate percentage
    for region in region_data:
        region_data[region]["percentage"] = round(
            (region_data[region]["total_sales"] / total_sales_all) * 100, 2
        )

    # Sort by total_sales descending
    sorted_regions = dict(
        sorted(
            region_data.items(),
            key=lambda x: x[1]["total_sales"],
            reverse=True
        )
    )

    return sorted_regions


def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold
    """
    product_data = {}

    for tx in transactions:
        product = tx["ProductName"]
        qty = tx["Quantity"]
        revenue = qty * tx["UnitPrice"]

        if product not in product_data:
            product_data[product] = {
                "quantity": 0,
                "revenue": 0.0
            }

        product_data[product]["quantity"] += qty
        product_data[product]["revenue"] += revenue

    # Convert to list of tuplesl
    product_list = [
        (product, data["quantity"], data["revenue"])
        for product, data in product_data.items()
    ]

    # Sort by total quantity sold
    product_list.sort(key=lambda x: x[1], reverse=True)

    return product_list[:n]

def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns
    """
    customer_data = {}

    for tx in transactions:
        cid = tx["CustomerID"]
        amount = tx["Quantity"] * tx["UnitPrice"]
        product = tx["ProductName"]

        if cid not in customer_data:
            customer_data[cid] = {
                "total_spent": 0.0,
                "purchase_count": 0,
                "products_bought": set()
            }

        customer_data[cid]["total_spent"] += amount
        customer_data[cid]["purchase_count"] += 1
        customer_data[cid]["products_bought"].add(product)

    # Final formatting
    for cid in customer_data:
        total = customer_data[cid]["total_spent"]
        count = customer_data[cid]["purchase_count"]

        customer_data[cid]["avg_order_value"] = round(total / count, 2)
        customer_data[cid]["products_bought"] = sorted(
            list(customer_data[cid]["products_bought"])
        )

    # Sort by total_spent descending
    sorted_customers = dict(
        sorted(
            customer_data.items(),
            key=lambda x: x[1]["total_spent"],
            reverse=True
        )
    )

    return sorted_customers

def daily_sales_trend(transactions):
    daily_data = {}

    for t in transactions:
        date = t['Date']
        amount = t['Quantity'] * t['UnitPrice']
        customer = t['CustomerID']

        if date not in daily_data:
            daily_data[date] = {
                'revenue': 0.0,
                'transaction_count': 0,
                'unique_customers': set()
            }

        daily_data[date]['revenue'] += amount
        daily_data[date]['transaction_count'] += 1
        daily_data[date]['unique_customers'].add(customer)

    # convert sets to counts
    for date in daily_data:
        daily_data[date]['unique_customers'] = len(daily_data[date]['unique_customers'])

    # sort by date
    return dict(sorted(daily_data.items()))

def find_peak_sales_day(transactions):
    daily = {}

    for t in transactions:
        date = t['Date']
        amount = t['Quantity'] * t['UnitPrice']

        if date not in daily:
            daily[date] = {'revenue': 0.0, 'count': 0}

        daily[date]['revenue'] += amount
        daily[date]['count'] += 1

    peak_date = None
    max_revenue = 0
    max_count = 0

    for date, data in daily.items():
        if data['revenue'] > max_revenue:
            peak_date = date
            max_revenue = data['revenue']
            max_count = data['count']
    return (peak_date, max_revenue, max_count)

print("DATA_PROCESSOR FILE LOADED")

def enrich_sales_data(transactions, product_mapping):
    enriched = []

    for tx in transactions:
        new_tx = tx.copy()

        try:
            # Extract numeric product ID (P101 → 101)
            pid = int(tx["ProductID"].replace("P", ""))

            if pid in product_mapping:
                product = product_mapping[pid]

                new_tx["API_Category"] = product["category"]
                new_tx["API_Brand"] = product["brand"]
                new_tx["API_Rating"] = product["rating"]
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

        enriched.append(new_tx)

    return enriched

from datetime import datetime

def save_enriched_data(enriched_transactions, filename="data/enriched_sales_data.txt"):
    header = [
        "TransactionID", "Date", "ProductID", "ProductName",
        "Quantity", "UnitPrice", "CustomerID", "Region",
        "API_Category", "API_Brand", "API_Rating", "API_Match"
    ]

    with open(filename, "w", encoding="utf-8") as f:
        f.write("|".join(header) + "\n")

        for tx in enriched_transactions:
            row = [
                str(tx.get("TransactionID", "")),
                str(tx.get("Date", "")),
                str(tx.get("ProductID", "")),
                str(tx.get("ProductName", "")),
                str(tx.get("Quantity", "")),
                str(tx.get("UnitPrice", "")),
                str(tx.get("CustomerID", "")),
                str(tx.get("Region", "")),
                str(tx.get("API_Category", "")),
                str(tx.get("API_Brand", "")),
                str(tx.get("API_Rating", "")),
                str(tx.get("API_Match", ""))
            ]

            f.write("|".join(row) + "\n")

    print(f"Enriched data saved to {filename}")

def generate_sales_report(transactions, enriched_transactions, output_file='output/sales_report.txt'):
    with open(output_file, 'w', encoding='utf-8') as f:

        # ========= HEADER =========
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write("=" * 50 + "\n")
        f.write("          SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {now}\n")
        f.write(f"     Records Processed: {len(transactions)}\n")
        f.write("=" * 50 + "\n\n")

        # ========= OVERALL SUMMARY =========
        total_revenue = calculate_total_revenue(transactions)
        avg_order = total_revenue / len(transactions) if transactions else 0

        dates = sorted(tx["Date"] for tx in transactions)
        date_range = f"{dates[0]} to {dates[-1]}" if dates else "N/A"

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Revenue:        ₹{total_revenue:,.2f}\n")
        f.write(f"Total Transactions:   {len(transactions)}\n")
        f.write(f"Average Order Value:  ₹{avg_order:,.2f}\n")
        f.write(f"Date Range:           {date_range}\n\n")

        # ========= REGION-WISE PERFORMANCE =========
        regions = region_wise_sales(transactions)

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Region':<10}{'Sales':<15}{'% Total':<12}{'Transactions'}\n")

        for region, data in regions.items():
            f.write(
                f"{region:<10}"
                f"₹{data['total_sales']:,.2f}   "
                f"{data['percentage']:<10}% "
                f"{data['transaction_count']}\n"
            )
        f.write("\n")

        # ========= TOP 5 PRODUCTS =========
        f.write("TOP 5 PRODUCTS\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Rank':<5}{'Product':<20}{'Qty':<8}{'Revenue'}\n")

        top_products = top_selling_products(transactions, 5)
        for i, (name, qty, revenue) in enumerate(top_products, start=1):
            f.write(f"{i:<5}{name:<20}{qty:<8}₹{revenue:,.2f}\n")
        f.write("\n")

        # ========= TOP 5 CUSTOMERS =========
        f.write("TOP 5 CUSTOMERS\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Rank':<5}{'Customer':<12}{'Spent':<15}{'Orders'}\n")

        customers = list(customer_analysis(transactions).items())[:5]
        for i, (cid, data) in enumerate(customers, start=1):
            f.write(
                f"{i:<5}{cid:<12}₹{data['total_spent']:,.2f}   {data['purchase_count']}\n"
            )
        f.write("\n")

        # ========= DAILY SALES TREND =========
        f.write("DAILY SALES TREND\n")
        f.write("-" * 50 + "\n")
        f.write(f"{'Date':<12}{'Revenue':<15}{'Txns':<8}{'Customers'}\n")

        daily = daily_sales_trend(transactions)
        for date, data in daily.items():
            f.write(
                f"{date:<12}₹{data['revenue']:,.2f}   "
                f"{data['transaction_count']:<8}"
                f"{data['unique_customers']}\n"
            )
        f.write("\n")

        # ========= PRODUCT PERFORMANCE ANALYSIS =========
        peak_date, peak_rev, peak_count = find_peak_sales_day(transactions)

        f.write("PRODUCT PERFORMANCE ANALYSIS\n")
        f.write("-" * 50 + "\n")
        f.write(f"Best Selling Day: {peak_date} (₹{peak_rev:,.2f}, {peak_count} transactions)\n\n")

        # ========= API ENRICHMENT SUMMARY =========
        enriched_ok = [t for t in enriched_transactions if t.get("API_Match")]
        enriched_fail = [t for t in enriched_transactions if not t.get("API_Match")]

        success_rate = (
            (len(enriched_ok) / len(enriched_transactions)) * 100
            if enriched_transactions else 0
        )

        f.write("API ENRICHMENT SUMMARY\n")
        f.write("-" * 50 + "\n")
        f.write(f"Total Products Enriched: {len(enriched_ok)}\n")
        f.write(f"Success Rate: {success_rate:.2f}%\n")
        f.write("Failed Product IDs:\n")

        for t in enriched_fail:
            f.write(f"- {t['ProductID']}\n")

            print(f"Sales report generated: {output_file}")
            












