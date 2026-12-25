import json
import os


def remove_key(value, key):
    """Recursively remove every occurrence of key from a JSON structure."""
    if isinstance(value, dict):
        value.pop(key, None)
        for child in value.values():
            remove_key(child, key)
    elif isinstance(value, list):
        for child in value:
            remove_key(child, key)


def main():
    file_path = input("Enter the path to the JSON file: ").strip().strip('"')
    key = input("Enter the key to remove: ").strip()

    if not os.path.isfile(file_path):
        print("Error: JSON file not found.")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        remove_key(data, key)

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print(f"Removed key '{key}' from {file_path}")
    except json.JSONDecodeError as error:
        print(f"Error: Invalid JSON file - {error}")
    except OSError as error:
        print(f"Error: Unable to read or write the file - {error}")


if __name__ == "__main__":
    main()
