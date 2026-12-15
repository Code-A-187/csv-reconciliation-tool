import csv

def read_csv(file_path):
    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty or has no headers")
        headers = [x.strip() for x in reader.fieldnames]
        records = [{key.strip(): value.strip() for key, value in record.items()} for record in reader]


    return headers, records


def validate_headers(old_headers, new_headers, key_column):

    if not old_headers or not new_headers:
        raise ValueError("One or both files have missing headers")

    stripped_old_headers = []
    for header in old_headers:
        stripped_old_headers.append(header.strip())

    stripped_new_headers = []
    for header in new_headers:
            stripped_new_headers.append(header.strip())

    if "" in stripped_old_headers or "" in stripped_new_headers:
        raise ValueError("Empty column name found")

    if key_column not in stripped_old_headers or key_column not in stripped_new_headers:
        raise ValueError("Key column missing")

    if len(stripped_old_headers) != len(set(stripped_old_headers)):
        raise ValueError("Duplicate headers in old file")

    if len(stripped_new_headers) != len(set(stripped_new_headers)):
        raise ValueError("Duplicate headers in new file")

    if set(stripped_old_headers) != set(stripped_new_headers):
        raise ValueError("The files have different columns.")

    return stripped_old_headers, stripped_new_headers


def validate_records(records, key_column):
    
    seen_ids = set()

    for record in records:
        if not record[key_column].strip():
            raise ValueError("ID can't be empty")
        
        if record[key_column] in seen_ids:
            raise ValueError("Duplicate IDs")
        
        seen_ids.add(record[key_column])

    return seen_ids

def build_lookup(records, key_column):

    lookup = {}

    for record in records:
        customer_id = record[key_column]
        lookup[customer_id] = record

    return lookup

def compare_ids(old_lookup, new_lookup):
    old_ids = set(old_lookup)
    new_ids = set(new_lookup)

    added_ids = new_ids - old_ids
    removed_ids = old_ids - new_ids
    common_ids = old_ids & new_ids

    return added_ids, removed_ids, common_ids

def compare_records(old_record, new_record):
    diff_values = set()
    for key in old_record.keys():
        if key in new_record and old_record[key] != new_record[key]:
            diff_values.add(key)

    return diff_values

def compare_data(old_lookup, new_lookup):
    added_ids, removed_ids, common_ids = compare_ids(old_lookup, new_lookup)

    data_list = []
    for customer_id in sorted(added_ids):
        data_list.append({
            "customer_id": customer_id, 
            "status": "added", 
            "changed_fields": set(),
            "old_values": {},
            "new_values": {
                field: value
                for field, value in new_lookup[customer_id].items()
                if field != "customer_id"}
            })

    for customer_id in sorted(removed_ids):
        data_list.append({
            "customer_id": customer_id, 
            "status": "removed", 
            "changed_fields": set(),
            "old_values": {
                field: value
                for field, value in old_lookup[customer_id].items() 
                if field != "customer_id"},
            "new_values": {},
            })
    
    for customer_id in sorted(common_ids):
        fields = compare_records(old_lookup[customer_id], new_lookup[customer_id])
        old_values = {}
        new_values = {}

        if fields:
            status = "modified"
            for field in fields:
                old_values[field] = old_lookup[customer_id][field]
                new_values[field] = new_lookup[customer_id][field]

        else:
            status = "unchanged"

        data_list.append({
            "customer_id": customer_id,
            "status": status,
            "changed_fields": fields,
            "old_values": old_values,
            "new_values": new_values
            })

    return data_list

def format_values(values):
    if not values:
        return ""

    parts = []
    for key, value in values.items():
        parts.append(f'{key}={value}')

    return "; ".join(parts)

def write_report(data_list, output_path):

    fieldnames = ["customer_id","status","changed_fields","old_values","new_values"]
    formatted_data = []

    for record in data_list:
        formatted_data.append({
            "customer_id": record["customer_id"],
            "status": record["status"],
            "changed_fields": ", ".join(sorted(record["changed_fields"])),
            "old_values": format_values(record["old_values"]),
            "new_values": format_values(record["new_values"])
        })
    with open(output_path, mode="w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(formatted_data)

def summarize_data(data_list):

    statuses = []

    for record in data_list:
        statuses.append(record["status"])

    return {
        "added": statuses.count("added"),
        "removed": statuses.count("removed"),
        "modified": statuses.count("modified"),
        "unchanged": statuses.count("unchanged"),
        "total": len(statuses),
    }

def main():

    try:
        old_headers, old_records = read_csv("old_customers.csv")
        new_headers, new_records = read_csv("new_customers.csv")
        key_column = "customer_id"

        old_headers, new_headers = validate_headers(
        old_headers, new_headers, key_column)


        validate_records(old_records, key_column)
        validate_records(new_records, key_column)

        old_lookup = build_lookup(old_records, key_column)
        new_lookup = build_lookup(new_records, key_column)

        data_list = compare_data(old_lookup, new_lookup)

        write_report(data_list, "comparison_report.csv")

        print(summarize_data(data_list))
    except ValueError as error:
        print(f"Validation error: {error}")

    except FileNotFoundError as error:
        print(f"File error: {error}")


if __name__ == "__main__":
    main()
