import json
import subprocess
from pathlib import Path

FOLDER_PATH = Path(
    r"C:\git\SCED-downloads\decomposed\language-pack\Polish - Campaigns\Polish-Campaigns.PolishC"
)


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
        .replace('"', "")
        .replace("”", "")
        .replace("„", "")
    )


def run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        check=False,
    )


def get_repo(folder: Path) -> Path | None:
    result = run_git(folder, "rev-parse", "--show-toplevel")
    if result.returncode != 0:
        return None
    return Path(result.stdout.decode("utf-8-sig").strip())


def get_tracked_files(repo: Path) -> list[str]:
    result = run_git(repo, "ls-files", "-z")
    if result.returncode != 0:
        return []
    return [path.decode("utf-8") for path in result.stdout.split(b"\0") if path]


def git_rename(repo: Path, source: str, target: str) -> str | None:
    result = run_git(repo, "mv", "-f", "--", source, target)
    if result.returncode == 0:
        return None
    return result.stderr.decode("utf-8", errors="replace").strip()


def display(text: object) -> str:
    return str(text).encode("ascii", errors="backslashreplace").decode("ascii")


def main() -> None:
    repo = get_repo(FOLDER_PATH)
    tracked_files = get_tracked_files(repo) if repo else []
    tracked_by_folded_name = {
        path.replace("\\", "/").casefold(): path for path in tracked_files
    }

    for path in FOLDER_PATH.rglob("*.json"):
        try:
            with path.open(encoding="utf-8-sig") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as error:
            print(f"Skipping {display(path.name)}: {display(error)}")
            continue

        nickname = data.get("Nickname") if isinstance(data, dict) else None
        guid = data.get("GUID") if isinstance(data, dict) else None
        if not isinstance(nickname, str):
            print(f"Skipping {display(path.name)}: " "no string 'Nickname' property")
            continue

        target = path.with_name(f"{sanitize(nickname)}.{guid}{path.suffix}")
        if target.exists() and target.resolve() != path.resolve():
            print(
                f"Skipping {display(path.name)}: "
                f"{display(target.name)} already exists"
            )
            continue

        try:
            tracked_source = None
            target_git_relative = None
            if repo:
                physical_relative = path.relative_to(repo).as_posix()
                tracked_source = tracked_by_folded_name.get(
                    physical_relative.casefold()
                )
                if tracked_source:
                    source_parent = tracked_source.rpartition("/")[0]
                    target_git_relative = (
                        f"{source_parent}/{target.name}"
                        if source_parent
                        else target.name
                    )

            existing_git_target = (
                tracked_by_folded_name.get(target_git_relative.casefold())
                if target_git_relative
                else None
            )
            if (
                existing_git_target
                and existing_git_target.casefold() != (tracked_source or "").casefold()
            ):
                print(
                    f"Skipping {display(path.name)}: "
                    f"{display(existing_git_target.rpartition('/')[2])} "
                    "already exists in Git"
                )
                continue

            if repo and tracked_source and target_git_relative:
                if target_git_relative.casefold() == tracked_source.casefold():
                    if target_git_relative == tracked_source:
                        continue
                    source_parent = tracked_source.rpartition("/")[0]
                    temporary_name = path.name + ".rename-temp"
                    temporary_relative = (
                        f"{source_parent}/{temporary_name}"
                        if source_parent
                        else temporary_name
                    )
                    temporary = path.with_name(temporary_name)
                    if temporary.exists():
                        print(
                            f"Skipping {display(path.name)}: "
                            f"{display(temporary_name)} already exists"
                        )
                        continue

                    error = git_rename(repo, tracked_source, temporary_relative)
                    if error:
                        raise OSError(error)
                    error = git_rename(repo, temporary_relative, target_git_relative)
                    if error:
                        git_rename(repo, temporary_relative, tracked_source)
                        raise OSError(error)
                else:
                    error = git_rename(repo, tracked_source, target_git_relative)
                    if error:
                        raise OSError(error)
                print(f"Renamed {display(path.name)} -> {display(target.name)}")
            elif target.name == path.name:
                continue
            elif target.name.casefold() == path.name.casefold():
                temporary = path.with_name(path.name + ".rename-temp")
                path.rename(temporary)
                temporary.rename(target)
                print(f"Renamed {display(path.name)} -> {display(target.name)}")
            else:
                path.rename(target)
                print(f"Renamed {display(path.name)} -> {display(target.name)}")
        except OSError as error:
            print(f"Could not rename {display(path.name)}: {display(error)}")


if __name__ == "__main__":
    main()
