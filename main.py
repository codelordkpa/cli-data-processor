'''Build a command-line tool that reads a CSV of student/employee records, processes it using comprehensions, generators, and built-ins, and outputs a clean JSON report. This forces you to use every fundamental in a real context. What to build Accept a CSV file path as a CLI argument using argparse or sys.argv Parse records lazily using a generator function — do NOT load everything into memory at once Filter records using filter() and lambda (e.g., only employees with salary above threshold) Transform records using map() + dict comprehensions (rename keys, clean strings, cast types) Group by a field (e.g., department) using defaultdict Compute summary stats (avg salary, headcount per dept) using built-ins only — no pandas Write the output to a timestamped JSON file using pathlib and json.dump with indent Use a context manager for all file operations Handle FileNotFoundError, ValueError with clear error messages printed to stderr'''

from argparse import ArgumentParser
import json
import csv, sys
from html import parser
from collections import defaultdict
from pathlib import Path
from datetime import datetime

def read_csv_lazy(file_path):
    try:
        with open(file_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                yield row
    except FileNotFoundError:
        print(f"Error: File not found - {file_path}", file=sys.stderr)
    except ValueError as e:
        print(f"Error: Invalid data in CSV - {e}", file=sys.stderr)
        
def transform_record(record):
    try:
        return{
            k.strip().lower(): (
                int(v) if k.lower() == "age"
                else float(v) if k.lower() == "salary"
                else v.strip()
            )
            
            for k,v in record.items()
        }
    except ValueError as e: 
        print(f"Error: Invalid data type - {e}", file=sys.stderr)
        return None

def process_records(file_path, salary_threshold):
    records = read_csv_lazy(file_path)
    transform = map(transform_record, records)
    filtered = filter(lambda r : r.get("salary", 0)> salary_threshold, transform)
    
    grouped = defaultdict(list)
    
    for record in filtered:
        dept = record.get("department", "unknown")
        grouped[dept].append(record)
    
    report = {}
    
    for dept, recs in grouped.items():
        salaries = list(map(lambda x: x["salary"], recs))
        
        report[dept] = {
            "headcount": len(recs),
            "average_salary": sum(salaries) / len(salaries) if salaries else 0,
            "employees": recs
        }
    return report

def write_output(report, output_dir="output"):
    try:
        Path(output_dir).mkdir(exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = Path(output_dir) / f"report_{timestamp}.json"

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=4)

        print(f"Report saved to: {output_file}")

    except Exception as e:
        print(f"Error writing output: {e}", file=sys.stderr)

def main():
    parser = ArgumentParser(description="CSV to JSON reporter")
    parser.add_argument("file", help="employees.csv")
    parser.add_argument("--salary", type=float, default=0, help="1000")
    args = parser.parse_args()
    
    try:
        report = process_records(args.file, args.salary)
        write_output(report)

    except ValueError as e:
        print(f"Data Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
    
    