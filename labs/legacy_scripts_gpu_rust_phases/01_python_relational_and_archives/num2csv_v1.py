#!/usr/bin/env python3
"""
Name: num2csv_v1.py
Version: 1.0.0
Description: This script processes an input text file by removing spaces, double commas, periods, and newlines.
             The result is a comma-separated list of numbers saved to a CSV file with columns "index" and "value".
             The "index" column represents the 1-based position of the number in the processed list.
Usage: python num2csv_v1.py <input_file> <output_file>

Version History:
- v1.0.0: Initial version.
"""

import sys
import os
import csv

def main():
    # Validate input parameters
    if len(sys.argv) != 3:
        print("Error: Incorrect number of arguments.")
        print("Usage: python num2csv_v1.py <input_file> <output_file>")
        sys.exit(1)

    input_file_path = sys.argv[1]
    output_file_path = sys.argv[2]

    # Check if the input file exists
    if not os.path.exists(input_file_path):
        print(f"Error: The input file '{input_file_path}' does not exist.")
        sys.exit(1)

    try:
        # Read the file contents
        with open(input_file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1- Remove all spaces " ", double commas ",,", periods ".", end-of-line, and newlines.
        # Note: Order matters.
        
        # Removal
        processed_content = content.replace(" ", "")
        processed_content = processed_content.replace(",,", "") # Double commas
        processed_content = processed_content.replace(".", "")
        processed_content = processed_content.replace("\n", "").replace("\r", "")

        # 2- What remains is a list of numbers separated by a comma ",".
        # Split by comma to obtain the list
        numbers = [num for num in processed_content.split(',') if num]

        # 3- Convert this list into a CSV where the first column is "index" and the second column is "value".
        # 4- The "index" column contains the position of "value" in the list.
        # 5- The "value" column contains the number.
        
        with open(output_file_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['index', 'value']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for idx, value in enumerate(numbers):
                writer.writerow({'index': idx + 1, 'value': value})

        print(f"Process completed successfully. Data exported to: {output_file_path}")

    except Exception as e:
        print(f"An error occurred during processing: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
