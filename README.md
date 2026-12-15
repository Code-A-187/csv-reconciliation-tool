

# CSV Reconciliation Tool

A Python tool that compares two CSV files and identifies added, removed, modified, and unchanged records based on a unique customer ID.

## Features

- Compare two CSV files using `customer_id` as the unique key.
- Identify added, removed, modified, and unchanged records.
- Detect which fields have changed.
- Generate a detailed CSV comparison report.
- Display summary statistics.
- Validate CSV headers and records.
- Handle missing files, invalid columns, and duplicate IDs.
- Normalize whitespace in headers and values.

## Requirements

- Python 3.10 or later
- Python standard library only (no external dependencies).

## Project Structure

- `main.py` – application logic and execution workflow.
- `old_customers.csv` – sample input file containing the original records.
- `new_customers.csv` – sample input file containing the updated records.

## Usage

1. Clone or download the repository.
2. Place the two input CSV files in the project directory.
3. Run the application:

```bash
python main.py
```

The application generates `comparison_report.csv` and prints a summary to the terminal.

## Report Format

The generated report contains:

| Column           | Description                            |
| ---------------- | -------------------------------------- |
| `customer_id`    | Unique customer identifier             |
| `status`         | Added, removed, modified, or unchanged |
| `changed_fields` | Fields that differ between the files   |
| `old_values`     | Previous values                        |
| `new_values`     | Updated values                         |

## Example Summary

```text
{
    'added': 1,
    'removed': 1,
    'modified': 1,
    'unchanged': 1,
    'total': 4
}
```

## Technologies

- Python
- CSV module
- Dictionaries and sets
- Data validation and exception handling
