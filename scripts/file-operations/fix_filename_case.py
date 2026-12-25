import json
from pathlib import Path

FOLDER_PATH = Path(r"C:\git\SCED-downloads\decomposed\language-pack\Polish - Campaigns\Polish-Campaigns.PolishC")

def sanitize(nickname: str) -> str:
    """Remove spaces and periods from a nickname for use as a filename."""
    return (
        nickname.replace(" ", "")
        .replace(".", "")
        .replace("/", "")
        .replace("[", "")
        .replace("]", "")
        .replace(")", "")
        .replace("(", "")
        .replace("{", "")
        .replace("}", "")
        .replace("?", "")
        .replace("|", "")
        .replace("*", "")
        .replace(":", "")
        .replace("<", "")
        .replace(">", "")
        .replace("\"", "")
        .replace("”", "")
        .replace("„", "")
    )


def main() -> None:
    for path in FOLDER_PATH.rglob("*.json"):
        try:
            with path.open(encoding="utf-8-sig") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            print(f"Skipping {path.name}: {error}")
            continue

        nickname = data.get("Nickname") if isinstance(data, dict) else None
        guid = data.get("GUID") if isinstance(data, dict) else None
        if not isinstance(nickname, str):
            print(f"Skipping {path.name}: no string 'Nickname' property")
            continue

        target = path.with_name(f"{sanitize(nickname)}.{guid}{path.suffix}")
        if target.name == path.name:
            continue
        if target.exists() and target.resolve() != path.resolve():
            print(f"Skipping {path.name}: {target.name} already exists")
            continue

        try:
            # Use an intermediate name for case-only renames on Windows.
            if target.name.casefold() == path.name.casefold():
                temporary = path.with_name(path.name + ".rename-temp")
                path.rename(temporary)
                temporary.rename(target)
            else:
                path.rename(target)
            print(f"Renamed {path.name} -> {target.name}")
        except OSError as error:
            print(f"Could not rename {path.name}: {error}")


if __name__ == "__main__":
    main()
