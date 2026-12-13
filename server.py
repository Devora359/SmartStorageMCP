import hashlib
from collections import defaultdict

from mcp.server.mcpserver import MCPServer
import shutil

import os
from pathlib import Path

mcp = MCPServer("Smart Storage")


@mcp.tool()
def get_disk_space(drive: str = "C:/") -> dict:
    """Get total, used and free disk space in GiB."""

    try:
        total, used, free = shutil.disk_usage(drive)

        gb = 1024 ** 3

        return {
            "drive": drive,
            "total_gb": round(total / gb, 2),
            "used_gb": round(used / gb, 2),
            "free_gb": round(free / gb, 2),
            "usage_percent": round(used / total * 100, 2)
        }

    except OSError as e:
        return {"error": str(e)}


@mcp.tool()
def find_large_files(
    folder: str = "Downloads",
    min_size_mb: int = 100,
    limit: int = 20
) -> dict:
    """Find large files in Downloads, Desktop or Documents."""

    allowed_folders = {
        "Downloads": Path.home() / "Downloads",
        "Desktop": Path.home() / "Desktop",
        "Documents": Path.home() / "Documents"
    }

    if folder not in allowed_folders:
        return {"error": "Folder is not allowed"}

    root_path = allowed_folders[folder]

    if not root_path.is_dir():
        return {"error": "Folder does not exist"}

    if min_size_mb < 0 or not 1 <= limit <= 100:
        return {"error": "Invalid parameters"}

    large_files = []
    mb = 1024 ** 2

    for root, dirs, files in os.walk(root_path):
        dirs[:] = [
            d for d in dirs
            if not (Path(root) / d).is_symlink()
            and not (Path(root) / d).is_junction()
        ]

        for file in files:
            file_path = Path(root) / file

            try:
                if file_path.is_symlink():
                    continue

                size = file_path.stat().st_size

                if size >= min_size_mb * mb:
                    large_files.append({
                        "name": file,
                        "path": str(file_path),
                        "size_mb": round(size / mb, 2)
                    })

            except OSError:
                continue

    large_files.sort(
        key=lambda file: file["size_mb"],
        reverse=True
    )

    return {
        "folder": folder,
        "total_found": len(large_files),
        "files": large_files[:limit]
    }


@mcp.tool()
def get_folder_size(folder: str = "Downloads") -> dict:
    """Calculate the total size of a folder."""

    allowed_folders = {
        "Downloads": Path.home() / "Downloads",
        "Desktop": Path.home() / "Desktop",
        "Documents": Path.home() / "Documents"
    }

    if folder not in allowed_folders:
        return {"error": "Folder is not allowed"}

    root_path = allowed_folders[folder]

    if not root_path.is_dir():
        return {"error": "Folder does not exist"}

    if root_path.is_symlink() or root_path.is_junction():
        return {"error": "Linked folder is not allowed"}

    total_size = 0
    file_count = 0
    folder_count = 0
    skipped = 0

    for root, dirs, files in os.walk(root_path):

        dirs[:] = [
            d for d in dirs
            if not (Path(root) / d).is_symlink()
            and not (Path(root) / d).is_junction()
        ]

        folder_count += len(dirs)

        for file in files:
            file_path = Path(root) / file

            try:
                if file_path.is_symlink():
                    continue

                total_size += file_path.stat().st_size
                file_count += 1

            except OSError:
                skipped += 1

    return {
        "folder": folder,
        "total_size_mb": round(total_size / 1024**2, 2),
        "total_size_gb": round(total_size / 1024**3, 2),
        "file_count": file_count,
        "folder_count": folder_count,
        "skipped_files": skipped
    }


def calculate_hash(file_path: Path) -> str:
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        while chunk := file.read(1024 * 1024):
            sha256.update(chunk)

    return sha256.hexdigest()


@mcp.tool()
def find_duplicate_files(
    folder: str = "All",
    min_size_mb: int = 10
) -> dict:
    """Find duplicate files by size and SHA-256."""

    allowed_folders = {
        "Downloads": Path.home() / "Downloads",
        "Desktop": Path.home() / "Desktop",
        "Documents": Path.home() / "Documents"
    }

    if folder == "All":
        roots = list(allowed_folders.values())
    elif folder in allowed_folders:
        roots = [allowed_folders[folder]]
    else:
        return {"error": "Folder is not allowed"}

    if min_size_mb < 1:
        return {"error": "Invalid minimum size"}

    files_by_size = defaultdict(list)
    skipped = 0

    # Group files by size
    for root_path in roots:

        if not root_path.is_dir():
            continue

        if root_path.is_symlink() or root_path.is_junction():
            continue

        for root, dirs, files in os.walk(root_path):

            dirs[:] = [
                d for d in dirs
                if not (Path(root) / d).is_symlink()
                and not (Path(root) / d).is_junction()
            ]

            for name in files:
                path = Path(root) / name

                try:
                    if path.is_symlink():
                        continue

                    size = path.stat().st_size

                    if size >= min_size_mb * 1024**2:
                        files_by_size[size].append(path)

                except OSError:
                    skipped += 1

    duplicates = []
    total_wasted = 0

    # Compare files with the same size
    for size, paths in files_by_size.items():

        if len(paths) < 2:
            continue

        files_by_hash = defaultdict(list)

        for path in paths:
            try:
                file_hash = calculate_hash(path)
                files_by_hash[file_hash].append(path)

            except OSError:
                skipped += 1

        for matching_files in files_by_hash.values():

            if len(matching_files) > 1:

                wasted = size * (len(matching_files) - 1)
                total_wasted += wasted

                duplicates.append({
                    "size_mb": round(size / 1024**2, 2),
                    "copies": len(matching_files),
                    "files": [str(p) for p in matching_files],
                    "potential_savings_mb": round(
                        wasted / 1024**2, 2
                    )
                })

    duplicates.sort(
        key=lambda group: group["potential_savings_mb"],
        reverse=True
    )

    return {
        "folder": folder,
        "duplicate_groups": len(duplicates),
        "potential_savings_gb": round(
            total_wasted / 1024**3, 2
        ),
        "skipped_files": skipped,
        "duplicates": duplicates
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
