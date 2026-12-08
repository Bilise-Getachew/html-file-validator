
import sys
from pathlib import Path

from validator import validate


def main():

    # Check whether the user provided a file path
    if len(sys.argv) != 2:
        print("Usage: python main.py <file.html>")
        return 1

    file_path = Path(sys.argv[1])

    # Check the file extension
    if file_path.suffix.lower() != ".html":
        print("Error: Please provide an .html file")
        return 1

    # Check whether the file exists
    if not file_path.is_file():
        print(f"Error: File not found: {file_path}")
        return 1

    try:
        # Read the HTML file using UTF-8
        html = file_path.read_text(encoding="utf-8")

        # Validate the HTML content
        validate(html)

        print("Valid HTML under the assignment rules")
        return 0

    except (ValueError, UnicodeError) as error:
        print(error)
        return 1

    except OSError as error:
        print(f"Error reading file: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
