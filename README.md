# Pharma Quote Consolidator

## Project Overview

The Pharma Quote Consolidator is a Python-based data processing pipeline that reads multiple JSON files containing pharmaceutical supplier quotations, extracts and consolidates the data, removes duplicate quotes, calculates order values, and generates a single CSV output file.

## Project Structure

```text
pharma-quote-consolidator/
├── data/
│   ├── quotes_incoming/       # Incoming JSON quotation files
│   └── output/                # Consolidated CSV output
├── logs/                      # Pipeline execution logs
├── src/
│   └── consolidate_quotes.py  # Main Python script
├── .gitignore
└── README.md
```

## Features

- Reads multiple JSON files from the incoming folder.
- Processes files in alphabetical order.
- Extracts supplier, material, pricing, and batch information.
- Handles missing supplier country and discount values using default values.
- Removes duplicate quotations using quote IDs.
- Calculates gross and net order values.
- Generates UTC processing timestamps.
- Exports consolidated records into a CSV file.
- Maintains execution logs in both the terminal and a log file.

## Technologies Used

- Python 3
- JSON
- CSV
- pathlib
- datetime
- logging

The project uses only Python's standard library and requires no external packages.

## How to Run

1. Make sure Python 3 is installed.
2. Place the JSON quotation files inside `data/quotes_incoming/`.
3. Open the project folder in VS Code.
4. Run the following command in the terminal:

```bash
python src/consolidate_quotes.py
```

## Output

The pipeline generates:

- `data/output/consolidated_quotes.csv` – Contains all unique consolidated quotation records.
- `logs/pipeline.log` – Contains execution details, warnings, and summary information.

## Processing Summary

For the supplied sample data:

| Metric                   | Result |
| ------------------------ | -----: |
| JSON files scanned       |      3 |
| Total quotes read        |      8 |
| Duplicate quotes skipped |      2 |
| Unique quotes written    |      6 |

## Duplicate Handling

The pipeline uses a Python set to track processed quote IDs. If a quote ID appears more than once, subsequent occurrences are skipped and a warning is recorded in the log file.

## Author

Pharma Quote Consolidator Project
