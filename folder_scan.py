import pathlib


def scan_folder(folder_path):
    """
    Scan the specified folder and return a list of file paths.

    Args:
        folder_path (str): The path to the folder to scan."""

    folder = pathlib.Path(folder_path)
    if not folder.is_dir():
        raise ValueError(f"{folder_path} is not a valid directory.")

    file_paths = [str(file) for file in folder.iterdir() if file.is_file()]
    return file_paths


def categorize_files(file_paths):
    """
    Categorize files based on their extensions.

    Args:
        file_paths (list): A list of file paths to categorize.

    Returns:
        dict: A dictionary where keys are file extensions and values are lists of file paths.
    """
    categorized_files = {}
    for file_path in file_paths:
        extension = pathlib.Path(file_path).suffix
        if extension not in categorized_files:
            categorized_files[extension] = []
        categorized_files[extension].append(file_path)
    return categorized_files
