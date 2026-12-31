import os

# --- CONFIGURATION ---

SEARCH_FOLDERS = [
    r"C:\git\SCED\objects",
]

# All of these must be present in the file
INCLUDE_FILTERS = ['"Thickness":', '"scaleY": 0.17']

# None of these can be present in the file (leave empty [] if none)
EXCLUDE_FILTERS = ['"scaleY": 1']

# Each pair is (text to find, replacement text)
REPLACEMENT_PAIRS = [
    ('"Thickness": 0.3', '"Thickness": 0.05'),
    ('"scaleY": 0.17', '"scaleY": 1'),
]

# Folders to skip during the walk
SKIP_DIRS = {".git", ".github", ".vscode"}


def search_and_replace():
    match_count = 0
    updated_count = 0
    visited_files = set()

    for search_folder in SEARCH_FOLDERS:
        for root, dirs, files in os.walk(search_folder):
            dirs[:] = [directory for directory in dirs if directory not in SKIP_DIRS]

            for file in files:
                file_path = os.path.join(root, file)
                normalized_path = os.path.normcase(os.path.abspath(file_path))

                if normalized_path in visited_files:
                    continue
                visited_files.add(normalized_path)

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    must_have = all(text in content for text in INCLUDE_FILTERS)
                    must_not_have = any(text in content for text in EXCLUDE_FILTERS)

                    if must_have and not must_not_have:
                        match_count += 1
                        print(f"Matched:  {file_path}")

                        updated_content = content
                        for original, replacement in REPLACEMENT_PAIRS:
                            updated_content = updated_content.replace(
                                original, replacement
                            )

                        if updated_content != content:
                            with open(file_path, "w", encoding="utf-8") as f:
                                f.write(updated_content)
                            updated_count += 1
                            print(f"Replaced: {file_path}")

                except (OSError, UnicodeError) as error:
                    print(f"Error at {file_path}: {error}")

    print("-" * 30)
    print(f"Done! Matched {match_count} files; updated {updated_count} files.")


if __name__ == "__main__":
    search_and_replace()
