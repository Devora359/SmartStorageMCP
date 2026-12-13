from server import find_duplicate_files

from server import find_large_files, get_disk_space


def show_large_files(folder):
    result = find_large_files(folder, 100, 20)

    if "error" in result:
        print(result["error"])
        return

    print("=" * 60)
    print(f"תיקייה: {folder}")
    print(f"נמצאו {result['total_found']} קבצים גדולים")
    print("=" * 60)

    total = 0

    for index, file in enumerate(result["files"], 1):

        print(f"\nקובץ מספר {index}")
        print(f"שם: {file['name']}")
        print(f"גודל: {file['size_mb']:.2f} MB")
        print(f"מיקום: {file['path']}")
        print("-" * 60)

        total += file["size_mb"]

    print(f"\nנפח כולל של הקבצים המוצגים: {total / 1024:.2f} GB")


def show_duplicates(folder="All", min_size_mb=10):

    print("מתבצעת סריקת קבצים כפולים...")
    print("יש להמתין לסיום הסריקה.")

    result = find_duplicate_files(folder, min_size_mb)

    if "error" in result:
        print(result["error"])
        return

    print("\n" + "=" * 60)
    print("דוח קבצים כפולים")
    print("=" * 60)

    print(f"קבוצות כפולות: {result['duplicate_groups']}")
    print(f"מקום אפשרי לפינוי: "
          f"{result['potential_savings_gb']} GB")

    for index, group in enumerate(result["duplicates"], 1):

        print(f"\nקבוצה מספר {index}")
        print(f"מספר עותקים: {group['copies']}")
        print(f"גודל כל עותק: {group['size_mb']} MB")

        for number, path in enumerate(group["files"], 1):
            print(f"עותק {number}: {path}")

        print(f"מקום אפשרי לפינוי: "
              f"{group['potential_savings_mb']} MB")

        print("-" * 60)


if __name__ == "__main__":
    disk = get_disk_space()

    if "error" not in disk:
        print(f"מקום פנוי במחשב: {disk['free_gb']} GB")

    show_large_files("Downloads")
    show_large_files("Desktop")
