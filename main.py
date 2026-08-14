import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path

from actions import execute_organisation_plan
from folder_scan import scan_folder
from utilities import create_organisation_plan

# App theme configuration
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

# create window
window = ctk.CTk()
window.title("SmartSort")
window.geometry("800x600")
window.minsize(760, 560)

header_frame = ctk.CTkFrame(window, corner_radius=10)
header_frame.pack(fill="x", padx=20, pady=(20, 10))

controls_frame = ctk.CTkFrame(window, corner_radius=10)
controls_frame.pack(fill="x", padx=20, pady=10)

preview_frame = ctk.CTkFrame(window, corner_radius=10)
preview_frame.pack(fill="both", expand=True, padx=20, pady=10)

action_frame = ctk.CTkFrame(window, corner_radius=10)
action_frame.pack(side="bottom", fill="x", padx=20, pady=(10, 20))

title_label = ctk.CTkLabel(
    header_frame,
    text="SmartSort",
    font=ctk.CTkFont(size=24, weight="bold"),
)
title_label.pack(anchor="w", padx=16, pady=(12, 2))

subtitle_label = ctk.CTkLabel(
    header_frame,
    text="Smart file organization made simple",
    font=ctk.CTkFont(size=13),
)
subtitle_label.pack(anchor="w", padx=16, pady=(0, 12))

selected_folder_path = None
organisation_plan = None

controls_title_label = ctk.CTkLabel(
    controls_frame,
    text="SELECT FOLDER",
    font=ctk.CTkFont(size=13, weight="bold"),
)
controls_title_label.pack(anchor="w", padx=16, pady=(12, 4))

folder_path_label = ctk.CTkLabel(
    controls_frame,
    text="No folder selected.",
    anchor="w",
    justify="left",
)
folder_path_label.pack(fill="x", padx=16, pady=(0, 10))

buttons_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
buttons_frame.pack(anchor="w", padx=16, pady=(0, 12))

preview_label = ctk.CTkLabel(
    preview_frame,
    text="ORGANISATION PREVIEW",
    font=ctk.CTkFont(size=13, weight="bold"),
)
preview_label.pack(anchor="w", padx=16, pady=(12, 6))

preview_text = ctk.CTkTextbox(preview_frame, corner_radius=8)
preview_text.pack(fill="both", expand=True, padx=16, pady=(0, 12))
preview_text.insert("1.0", "No files found to organize.")
preview_text.configure(state="disabled")

organize_button = ctk.CTkButton(
    action_frame,
    text="Organize Files",
    command=lambda: None,
    width=180,
    height=40,
    state="disabled",
    font=ctk.CTkFont(size=14, weight="bold"),
)
organize_button.pack(pady=(12, 6))

status_label = ctk.CTkLabel(
    action_frame,
    text="Status: Select a folder to begin.",
)
status_label.pack(pady=(0, 12))


def render_plan_preview(plan, folder_path):
    """
    Render the organisation plan in the preview text area.

    Args:
        plan (dict): Organisation plan returned by create_organisation_plan.
        folder_path (str): Base folder selected by the user.
    """
    preview_text.configure(state="normal")
    preview_text.delete("1.0", "end")

    if not plan:
        preview_text.insert("1.0", "No files found to organize.")
        preview_text.configure(state="disabled")
        return

    base_folder = Path(folder_path)

    for category, planned_files in plan.items():
        file_count = len(planned_files)
        count_label = "file" if file_count == 1 else "files"
        preview_text.insert("end", f"{category:<28} {file_count} {count_label}\n")
        for source_path, destination_path in planned_files:
            source_name = Path(source_path).name
            relative_destination = Path(destination_path).relative_to(base_folder)
            preview_text.insert(
                "end",
                f"  {source_name} -> {relative_destination}\n",
            )
        preview_text.insert("end", "\n")

    preview_text.configure(state="disabled")


def ask_organize_confirmation(plan):
    """
    Show a confirmation dialog before organizing files.

    Args:
        plan (dict): Organisation plan to summarize.

    Returns:
        bool: True if user confirms, otherwise False.
    """
    total_files = sum(len(files) for files in plan.values())
    rename_count = sum(
        1
        for planned_files in plan.values()
        for source_path, destination_path in planned_files
        if Path(source_path).name != Path(destination_path).name
    )

    dialog = ctk.CTkToplevel(window)
    dialog.title("Confirm Organization")
    dialog.transient(window)
    dialog.grab_set()
    dialog.resizable(False, False)
    dialog.geometry("520x460")

    frame = ctk.CTkFrame(dialog, corner_radius=10)
    frame.pack(fill="both", expand=True)

    heading = ctk.CTkLabel(
        frame,
        text=f"Ready to organize {total_files} files",
        font=ctk.CTkFont(size=16, weight="bold"),
    )
    heading.pack(anchor="w", padx=18, pady=(16, 8))

    for category, files in plan.items():
        count = len(files)
        count_label = "file" if count == 1 else "files"
        ctk.CTkLabel(
            frame,
            text=f"{category:<12} {count} {count_label}",
            anchor="w",
            justify="left",
            font=ctk.CTkFont(family="Consolas", size=12),
        ).pack(anchor="w", padx=18)

    if rename_count > 0:
        rename_label = "file will" if rename_count == 1 else "files will"
        ctk.CTkLabel(
            frame,
            text=f"\n{rename_count} {rename_label} be renamed due to name conflicts.",
            anchor="w",
            justify="left",
            text_color="#B45309",
        ).pack(anchor="w", padx=18)

    ctk.CTkLabel(
        frame,
        text="\nAre you sure you want to continue?",
        anchor="w",
        justify="left",
    ).pack(anchor="w", padx=18, pady=(2, 10))

    decision = {"confirmed": False}

    def on_cancel():
        decision["confirmed"] = False
        dialog.destroy()

    def on_confirm():
        decision["confirmed"] = True
        dialog.destroy()

    button_frame = ctk.CTkFrame(frame, fg_color="transparent")
    button_frame.pack(anchor="e", padx=18, pady=(0, 16))

    cancel_button = ctk.CTkButton(
        button_frame, text="Cancel", width=120, command=on_cancel
    )
    cancel_button.pack(side="left", padx=(0, 8))

    confirm_button = ctk.CTkButton(
        button_frame,
        text="Organize",
        width=120,
        command=on_confirm,
    )
    confirm_button.pack(side="left")

    dialog.bind("<Escape>", lambda _event: on_cancel())
    dialog.protocol("WM_DELETE_WINDOW", on_cancel)
    dialog.wait_window()

    return decision["confirmed"]


def show_organisation_result(results):
    """
    Show a detailed result dialog with separate success and failure sections.

    Args:
        results (dict): Result from execute_organisation_plan.
    """
    successful_operations = results["successful"]
    failed_operations = results["failed"]

    successful_count = len(successful_operations)
    failed_count = len(failed_operations)

    dialog = ctk.CTkToplevel(window)
    dialog.title("Organisation Result")
    dialog.transient(window)
    dialog.grab_set()
    dialog.resizable(False, False)
    dialog.geometry("700x500")

    frame = ctk.CTkFrame(dialog, corner_radius=10)
    frame.pack(fill="both", expand=True)

    ctk.CTkLabel(
        frame,
        text="Organisation Complete",
        font=ctk.CTkFont(size=16, weight="bold"),
    ).pack(anchor="w", padx=18, pady=(16, 8))

    summary_color = "#166534" if failed_count == 0 else "#B45309"
    ctk.CTkLabel(
        frame,
        text=f"Successful: {successful_count}    Failed: {failed_count}",
        text_color=summary_color,
        font=ctk.CTkFont(size=13, weight="bold"),
    ).pack(anchor="w", padx=18, pady=(0, 10))

    success_title = f"Successful Operations ({successful_count})"
    ctk.CTkLabel(
        frame,
        text=success_title,
        anchor="w",
        justify="left",
        text_color="#166534",
        font=ctk.CTkFont(size=12, weight="bold"),
    ).pack(anchor="w", padx=18)

    success_box = ctk.CTkTextbox(frame, corner_radius=8, height=120)
    success_box.pack(fill="x", padx=18, pady=(4, 10))

    if successful_operations:
        for source_path, destination_path in successful_operations:
            source_name = Path(source_path).name
            destination_name = Path(destination_path).name
            success_box.insert("end", f"- {source_name} -> {destination_name}\n")
    else:
        success_box.insert("end", "- None\n")
    success_box.configure(state="disabled")

    failed_title = f"Failed Operations ({failed_count})"
    ctk.CTkLabel(
        frame,
        text=failed_title,
        anchor="w",
        justify="left",
        text_color="#B91C1C",
        font=ctk.CTkFont(size=12, weight="bold"),
    ).pack(anchor="w", padx=18)

    failed_box = ctk.CTkTextbox(frame, corner_radius=8, height=140)
    failed_box.pack(fill="both", expand=True, padx=18, pady=(4, 10))

    if failed_operations:
        for file_path, error_message in failed_operations:
            failed_box.insert("end", f"- {Path(file_path).name}: {error_message}\n")
    else:
        failed_box.insert("end", "- None\n")
    failed_box.configure(state="disabled")

    close_button = ctk.CTkButton(
        dialog, text="Close", width=120, command=dialog.destroy
    )
    close_button.pack(pady=(0, 12))

    dialog.bind("<Escape>", lambda _event: dialog.destroy())
    dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
    dialog.wait_window()


# customize for user as preview info
def scan_and_display(folder_path):
    try:
        file_paths = scan_folder(folder_path)
        plan = create_organisation_plan(file_paths, folder_path)

        total_files = len(file_paths)
        total_categories = len(plan)

        result_message = (
            f"SmartSort found {total_files} files across {total_categories} categories."
        )

        status_label.configure(text=f"Status: Ready to organize {total_files} files.")
        render_plan_preview(plan, folder_path)
        organize_button.configure(state="normal" if total_files > 0 else "disabled")

        return plan

    except ValueError as e:
        messagebox.showerror("Error", str(e))
        status_label.configure(text="Status: No valid folder selected.")
        render_plan_preview({}, folder_path)
        organize_button.configure(state="disabled")
        return None


def run_organisation():
    global organisation_plan

    if not organisation_plan:
        messagebox.showwarning(
            "No Plan", "Scan a folder first to build an organisation plan."
        )
        return

    if not ask_organize_confirmation(organisation_plan):
        return

    results = execute_organisation_plan(organisation_plan)
    successful_count = len(results["successful"])
    failed_count = len(results["failed"])

    summary_message = f"Organized: {successful_count}\nFailed: {failed_count}"

    if failed_count > 0:
        summary_message += "\n\nFailed files:\n"
        for file_path, error_message in results["failed"]:
            summary_message += f"- {Path(file_path).name}: {error_message}\n"

    if failed_count == 0:
        organisation_plan = None
        organize_button.configure(state="disabled")
        status_label.configure(
            text="Status: Organization complete. Select and scan again."
        )
    else:
        status_label.configure(
            text="Status: Completed with failures. Review result details."
        )

    show_organisation_result(results)


# create button to select folder
def select_folder():
    global selected_folder_path
    global organisation_plan

    folder_path = filedialog.askdirectory()
    if folder_path:
        selected_folder_path = folder_path
        organisation_plan = None
        organize_button.configure(state="disabled")
        folder_path_label.configure(text=folder_path)
        status_label.configure(text="Status: Folder selected. Click Scan Folder.")
        render_plan_preview({}, folder_path)
    else:
        messagebox.showwarning("No Folder Selected", "Please select a folder.")


def scan_selected_folder():
    global organisation_plan

    if selected_folder_path:
        organisation_plan = scan_and_display(selected_folder_path)
    else:
        messagebox.showwarning(
            "No Folder Selected",
            "Please select a folder first.",
        )


select_folder_button = ctk.CTkButton(
    buttons_frame, text="Select Folder", command=select_folder
)
select_folder_button.pack(side="left", padx=(0, 10))

scan_button = ctk.CTkButton(
    buttons_frame,
    text="Scan Folder",
    command=scan_selected_folder,
)
scan_button.pack(side="left")

organize_button.configure(command=run_organisation)

# display window
window.mainloop()
