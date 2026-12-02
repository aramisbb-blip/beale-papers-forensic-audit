import sys
import os

def filter_numbers():
    # Validate that the 3 required parameters were provided
    if len(sys.argv) != 4:
        print("Usage: python script.py <source_file> <limit_number> <target_file>")
        return

    source_file = sys.argv[1]
    try:
        # Convert the limit to an integer for comparison
        limit = int(float(sys.argv[2]))
    except ValueError:
        print("Error: The second parameter (limit) must be an integer.")
        return
    
    output_filename = sys.argv[3]

    # 1. Read the file and clean the contents
    if not os.path.exists(source_file):
        print(f"Error: File '{source_file}' does not exist.")
        return

    with open(source_file, 'r') as f:
        # Remove spaces, newlines (\n), and carriage returns (\r)
        content = f.read().replace(".", "").replace(" ", "").replace("\n", "").replace("\r", "")

    # 2. Process the comma-separated list of numbers
    # Filter empty strings in case of consecutive commas
    string_list = [n for n in content.split(',') if n]
    
    results = []
    for s in string_list:
        try:
            # Convert to float first and then int to avoid errors with strings like "10.0"
            num = int(float(s))
            if num > limit:
                results.append(str(num))
        except ValueError:
            print(f"Warning: '{s}' is not a valid number and will be ignored.")

    # 3. Create the folder named after the script (without the .py extension)
    script_name = os.path.basename(sys.argv[0]).replace(".py", "")
    if not os.path.exists(script_name):
        os.makedirs(script_name)

    # 4. Save the results to the file inside the folder
    output_path = os.path.join(script_name, output_filename)
    with open(output_path, 'w') as f_out:
        f_out.write(",".join(results))

    print(f"Process completed. Results saved at: {output_path}")

if __name__ == "__main__":
    filter_numbers()
