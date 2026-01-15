def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues

    Returns: list of raw lines (strings)
    """

    encodings = ["utf-8", "latin-1", "cp1252"]

    for encoding in encodings:
        try:
            with open(filename, "r", encoding=encoding) as file:
                lines = file.readlines()

                # Skip header and remove empty lines
                cleaned_lines = []
                for line in lines[1:]:
                    if line.strip():
                        cleaned_lines.append(line.strip())

                return cleaned_lines

        except UnicodeDecodeError:
            continue

        except FileNotFoundError:
            print("Error: Sales data file not found.")
            return []

    print("Error: Unable to read file with supported encodings.")
    return []




