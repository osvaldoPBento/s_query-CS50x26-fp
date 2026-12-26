from pathlib import Path

def list_folder_files(path):
    items = []
    for item in Path(path).iterdir():
        if item.name.startswith('.'):
            continue
        items.append(item.name)

    return items
