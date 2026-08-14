import shutil


def execute_organisation_plan(organisation_plan):
    """
    Execute the organisation plan by moving files to their respective categories.

    Args:
        organisation_plan (dict): A dictionary where keys are categories and values are lists of file paths.

    Returns:
        dict: Summary of executed operations with successful and failed moves.
    """
    results = {"successful": [], "failed": []}

    for files in organisation_plan.values():
        for file_path, destination_path in files:
            try:
                destination_folder = destination_path.parent
                destination_folder.mkdir(parents=True, exist_ok=True)

                shutil.move(file_path, destination_path)
                results["successful"].append((file_path, destination_path))
            except Exception as e:
                results["failed"].append((file_path, str(e)))

    return results
