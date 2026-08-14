import pathlib

file_categories = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Video": [".mp4", ".avi", ".mov", ".mkv"],
    "Archives": [".zip", ".rar", ".tar", ".gz"],
    "Scripts": [".py", ".js", ".sh", ".bat"],
    "Executables": [".exe", ".msi", ".apk"],
    "Others": [],
}


def check_file_category(file_path):
    """
    Check the category of a file based on its extension.

    Args:
        file_path (str): The path to the file.

    Returns:
        str: The category of the file.
    """
    extension = pathlib.Path(file_path).suffix.lower()
    for category, extensions in file_categories.items():
        if extension in extensions:
            return category
    return "Others"


def sort_files_by_category(file_paths):
    """
    Sort files into categories based on their extensions.

    Args:
        file_paths (list): A list of file paths to sort.

    Returns:
        dict: A dictionary where keys are categories and values are lists of file paths.
    """
    categorized_files = {}
    for file_path in file_paths:
        category = check_file_category(file_path)
        if category not in categorized_files:
            categorized_files[category] = []
        categorized_files[category].append(file_path)
    return categorized_files


def get_unique_destination_path(destination_folder, file_name, reserved_paths=None):
    """
    Generate a unique destination path without conflicting with
    existing or already-reserved paths.
    """
    if reserved_paths is None:
        reserved_paths = set()

    file_path = pathlib.Path(file_name)
    destination_path = pathlib.Path(destination_folder) / file_name

    counter = 1

    while destination_path.exists() or destination_path in reserved_paths:
        new_file_name = f"{file_path.stem}_{counter}{file_path.suffix}"
        destination_path = pathlib.Path(destination_folder) / new_file_name
        counter += 1

    return destination_path


def create_organisation_plan(file_paths, folder):
    planned_destinations = set()
    organisation_plan = {}

    for file_path in file_paths:
        category = check_file_category(file_path)

        if category not in organisation_plan:
            organisation_plan[category] = []

        destination_folder = pathlib.Path(folder) / category

        destination_path = get_unique_destination_path(
            destination_folder, pathlib.Path(file_path).name, planned_destinations
        )

        planned_destinations.add(destination_path)

        organisation_plan[category].append((file_path, destination_path))

    return organisation_plan
