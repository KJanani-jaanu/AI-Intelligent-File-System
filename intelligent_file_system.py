
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil
import hashlib
import csv
from datetime import datetime

CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov"],
    "Audio": [".mp3", ".wav", ".aac", ".m4a"],
    "Archives": [".zip", ".rar", ".7z"],
    "Others": []
}

selected_folder = ""
file_records = []


def get_category(filename):
    extension = os.path.splitext(filename)[1].lower()

    for category, extensions in CATEGORIES.items():
        if extension in extensions:
            return category

    return "Others"


def scan_files():
    global file_records

    if not selected_folder:
        messagebox.showwarning("Warning", "Select a folder first.")
        return

    file_records = []
    tree.delete(*tree.get_children())

    for filename in os.listdir(selected_folder):
        path = os.path.join(selected_folder, filename)

        if os.path.isfile(path):
            category = get_category(filename)
            size = os.path.getsize(path)
            modified = os.path.getmtime(path)

            record = {
                "name": filename,
                "path": path,
                "category": category,
                "size": size,
                "modified": modified
            }

            file_records.append(record)

            date = datetime.fromtimestamp(modified).strftime(
                "%Y-%m-%d %H:%M"
            )

            tree.insert(
                "",
                tk.END,
                values=(
                    filename,
                    category,
                    f"{size / 1024:.2f} KB",
                    date
                )
            )

    update_dashboard()


def update_dashboard():
    total = len(file_records)

    dashboard.config(
        text=f"Total Files: {total}    |    "
        + "    ".join(
            f"{category}: {sum(1 for f in file_records if f['category'] == category)}"
            for category in CATEGORIES
        )
    )


def choose_folder():
    global selected_folder

    folder = filedialog.askdirectory()

    if folder:
        selected_folder = folder
        folder_label.config(text=folder)
        scan_files()


def organize_files():
    if not file_records:
        messagebox.showwarning("Warning", "Scan a folder first.")
        return

    if not messagebox.askyesno(
        "Confirm",
        "This will move files into category folders. Continue?"
    ):
        return

    moved = 0

    for record in file_records:
        category_folder = os.path.join(
            selected_folder,
            record["category"]
        )

        os.makedirs(category_folder, exist_ok=True)

        destination = os.path.join(
            category_folder,
            record["name"]
        )

        if os.path.abspath(record["path"]) == os.path.abspath(destination):
            continue

        if os.path.exists(destination):
            continue

        shutil.move(record["path"], destination)
        moved += 1

    scan_files()

    messagebox.showinfo(
        "Organisation Complete",
        f"{moved} files organised successfully!"
    )


def find_duplicates():
    if not file_records:
        messagebox.showwarning("Warning", "Scan a folder first.")
        return

    hashes = {}

    for record in file_records:
        try:
            with open(record["path"], "rb") as file:
                digest = hashlib.sha256(file.read()).hexdigest()

            hashes.setdefault(digest, []).append(record["name"])

        except OSError:
            continue

    duplicates = [
        names for names in hashes.values() if len(names) > 1
    ]

    output.delete("1.0", tk.END)
    output.insert(tk.END, "DUPLICATE FILE REPORT\n\n")

    if not duplicates:
        output.insert(tk.END, "No duplicate files found.")
    else:
        for group in duplicates:
            output.insert(
                tk.END,
                "Duplicate group:\n" + "\n".join(group) + "\n\n"
            )


def recommend_files():
    if not file_records:
        messagebox.showwarning("Warning", "Scan a folder first.")
        return

    recent = sorted(
        file_records,
        key=lambda f: f["modified"],
        reverse=True
    )[:5]

    output.delete("1.0", tk.END)
    output.insert(tk.END, "SMART FILE RECOMMENDATIONS\n\n")
    output.insert(
        tk.END,
        "Five most recently modified files:\n\n"
    )

    for record in recent:
        date = datetime.fromtimestamp(
            record["modified"]
        ).strftime("%Y-%m-%d %H:%M")

        output.insert(
            tk.END,
            f"{record['name']}\n"
            f"Category: {record['category']}\n"
            f"Last modified: {date}\n\n"
        )


def export_csv():
    if not file_records:
        messagebox.showwarning("Warning", "Scan a folder first.")
        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not filename:
        return

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow([
            "File Name", "Category", "Size in KB", "Modified Date"
        ])

        for record in file_records:
            writer.writerow([
                record["name"],
                record["category"],
                round(record["size"] / 1024, 2),
                datetime.fromtimestamp(
                    record["modified"]
                ).strftime("%Y-%m-%d %H:%M")
            ])

    messagebox.showinfo("Success", "CSV report saved successfully!")


# MAIN GUI
root = tk.Tk()
root.title("AI-Based Intelligent File System")
root.geometry("1100x750")
root.configure(bg="#eaf2f8")

title = tk.Label(
    root,
    text="AI-Based Intelligent File System",
    font=("Arial", 22, "bold"),
    bg="#eaf2f8",
    fg="#17365d"
)
title.pack(pady=15)

folder_label = tk.Label(
    root,
    text="No folder selected",
    bg="#eaf2f8",
    font=("Arial", 10)
)
folder_label.pack(pady=5)

button_frame = tk.Frame(root, bg="#eaf2f8")
button_frame.pack(pady=10)

buttons = [
    ("Select Folder", choose_folder, "#2874a6"),
    ("Scan Files", scan_files, "#148f77"),
    ("Organize Files", organize_files, "#d68910"),
    ("Find Duplicates", find_duplicates, "#884ea0"),
    ("Recommend Files", recommend_files, "#2471a3"),
    ("Export CSV", export_csv, "#117864")
]

for text, command, color in buttons:
    tk.Button(
        button_frame,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        padx=10,
        pady=8
    ).pack(side=tk.LEFT, padx=5)

dashboard = tk.Label(
    root,
    text="Total Files: 0",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8",
    fg="#17365d"
)
dashboard.pack(pady=12)

columns = ("Name", "Category", "Size", "Modified")

tree = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=14
)

for column in columns:
    tree.heading(column, text=column)
    tree.column(column, width=240)

tree.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

output = tk.Text(root, height=9, width=100, font=("Consolas", 10))
output.pack(padx=20, pady=10)

root.mainloop()
