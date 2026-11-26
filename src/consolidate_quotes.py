
import json
import csv
import logging
from pathlib import Path
from datetime import datetime, timezone

# Find the project directory
project_dir = Path(__file__).resolve().parent.parent

# Locate the incoming JSON folder
input_folder = project_dir / "data" / "quotes_incoming"

# Locate the output folder
output_folder = project_dir / "data" / "output"

# Create the output folder if it doesn't exist
output_folder.mkdir(parents=True, exist_ok=True)

# Define the output CSV file
output_file = output_folder / "consolidated_quotes.csv"

# Locate the logs folder
log_folder = project_dir / "logs"

# Create the logs folder if it doesn't exist
log_folder.mkdir(parents=True, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_folder / "pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logging.info("Pipeline started")

# Find all JSON files in alphabetical order
json_files = sorted(input_folder.glob("*.json"))
logging.info("Found %d JSON files", len(json_files))

# Track processed quote IDs
seen_quote_ids = set()

# Store all unique quotation records
all_quotes = []

# Track pipeline summary counts
total_quotes_read = 0
duplicates_skipped = 0

# Loop through all JSON files
for json_file in json_files:

    # Open and read the current JSON file
    with open(json_file, "r", encoding="utf-8") as file:
        data = json.load(file)
        total_quotes_read += len(data["quotes"])

    # Display batch information
    logging.info("Processing file: %s", json_file.name)
    print("Batch ID:", data["batch_id"])
    print("Submitted by:", data["submitted_by"])
    print("Number of quotes:", len(data["quotes"]))

    # Process every quote in the current file
    for quote in data["quotes"]:

        quote_id = quote["quote_id"]

        # Check for duplicates
        if quote_id in seen_quote_ids:
            logging.warning("Duplicate quote skipped: %s", quote_id)
            duplicates_skipped += 1
            continue

        # Remember this quote ID
        seen_quote_ids.add(quote_id)

        # Extract quotation details
        quote_record = {
            "quote_id": quote_id,
            "batch_id": data["batch_id"],
            "submitted_by": data["submitted_by"],
            "supplier_id": quote["supplier"]["id"],
            "supplier_name": quote["supplier"]["name"],
            "supplier_country": quote["supplier"].get("country", "UNKNOWN"),
            "material_code": quote["material"]["code"],
            "material_name": quote["material"]["name"],
            "unit_price_usd": quote["pricing"]["unit_price_usd"],
            "min_order_qty": quote["pricing"]["min_order_qty"],
            "discount_pct": quote["pricing"].get("discount_pct", 0.0),
            "valid_until": quote["valid_until"],"processed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        }

        # Calculate gross order value
        gross_order_value = round(
            quote_record["unit_price_usd"] * quote_record["min_order_qty"], 2
        )

        # Calculate net order value
        net_order_value = round(
            gross_order_value * (1 - quote_record["discount_pct"] / 100), 2
        )

        # Add calculated values to the record
        quote_record["gross_order_value"] = gross_order_value
        quote_record["net_order_value"] = net_order_value

        # Add the record to our collection
        all_quotes.append(quote_record)

        # Display the processed quote
        print("Quote ID:", quote_id)
        print("Supplier:", quote["supplier"]["name"])
        print("Material:", quote["material"]["name"])
        print("Gross Order Value:", gross_order_value)
        print("Net Order Value:", net_order_value)
        print("------------------------")

# Display final count
print("Total unique quotes collected:", len(all_quotes))

# Define CSV column names
fieldnames = [
    "quote_id",
    "batch_id",
    "submitted_by",
    "supplier_id",
    "supplier_name",
    "supplier_country",
    "material_code",
    "material_name",
    "unit_price_usd",
    "min_order_qty",
    "discount_pct",
    "gross_order_value",
    "net_order_value",
    "valid_until",
    "processed_at"
]

# Create and write the CSV file
with open(output_file, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)

    # Write column headings
    writer.writeheader()

    # Write all quotation records
    writer.writerows(all_quotes)

logging.info("CSV file created successfully: %s", output_file)
logging.info(
    "Summary: files_scanned=%d, quotes_read=%d, duplicates_skipped=%d, unique_quotes_written=%d",
    len(json_files),
    total_quotes_read,
    duplicates_skipped,
    len(all_quotes)
)
logging.info("Pipeline completed")