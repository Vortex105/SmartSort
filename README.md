# SmartSort

SmartSort is a desktop app that helps you organize files in a folder by category.
It scans a selected folder, builds an organization plan, previews the planned moves, asks for confirmation, and then executes the moves safely.

The GUI is built with CustomTkinter, and the file organization logic is kept separate in backend modules.

## Features

- Select a folder from a native folder picker.
- Scan only files in the selected folder (non-recursive).
- Categorize files by extension (Images, Documents, Audio, Video, Archives, Scripts, Executables, Others).
- Build an organization plan before moving anything.
- Preview planned moves in the app window.
- Handle name conflicts by generating unique destination names.
- Confirm before execution (Preview -> Confirm -> Execute flow).
- Execute moves with per-file error handling.
- Report successful and failed operations separately.
- Disable Organize action when no valid plan exists.
- Clear stale plan state after fully successful organization.

## Project Structure

- [main.py](main.py): CustomTkinter UI, user interaction flow, preview, confirmation, and result dialogs.
- [folder_scan.py](folder_scan.py): Folder scanning utilities.
- [utilities.py](utilities.py): Category detection, conflict-safe destination generation, and plan creation.
- [actions.py](actions.py): Execution of the move plan with success/failure collection.
- [requirements.txt](requirements.txt): Python dependencies.

## How It Works

1. User selects a folder.
2. SmartSort scans files in that folder.
3. SmartSort creates an organization plan:
   - Source file path
   - Destination path (with conflict-safe naming)
4. Plan is shown in preview.
5. User confirms organization.
6. SmartSort moves files and returns results:
   - `successful`: moved operations
   - `failed`: operations that raised exceptions with error messages

## Requirements

- Python 3.10+
- Windows, macOS, or Linux with a GUI environment

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

```bash
python main.py
```

## Notes on Behavior

- SmartSort currently scans only top-level files in the selected folder.
- Category folders (for example `Images` or `Documents`) are created as needed.
- If a filename already exists at destination, SmartSort generates names like `file_1.ext`, `file_2.ext`, etc.
- File move failures do not stop the whole run; other files continue processing.

## Example Result Shape

`execute_organisation_plan(...)` returns a summary dictionary in this shape:

```python
{
	"successful": [
		("C:/path/source1.jpg", "C:/path/Images/source1.jpg"),
	],
	"failed": [
		("C:/path/source2.pdf", "Permission denied"),
	],
}
```

## Future Improvements

- Optional recursive scanning.
- User-editable category rules.
- Undo support for recent moves.
- Exportable organization reports.
- Batch presets for repeated workflows.

## License

See [license](license).
