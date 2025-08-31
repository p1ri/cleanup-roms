#!/usr/bin/env python3

import os

# ====== CONFIGURATION ======
DEFAULT_DIRECTORY = os.path.expanduser("~/.config/retroarch/roms/")
SKIP_FILE = "skip.txt"
REPLACE_FILE = "replace.txt"

# ====== MENU & NAVIGATION ======
def main_menu(current_directory):
    print("\n========================================")
    print("        ROM Cleanup Utility")
    print("========================================")
    print(f"Current Directory: {current_directory}")
    if current_directory != DEFAULT_DIRECTORY:
        print("01) Change to Default Directory")
    print("1)  Change Working Directory")
    print("2)  List All ROM Files")
    print("3)  Search for Specific ROMs")
    print("4)  Delete/Tag Japanese ROMs")
    print("5)  Find and Manage ROMs by Size")
    print("6)  Reset skip.txt and replace.txt")
    print("0/q) Exit")
    print("========================================\n")

def change_directory(current_directory, default_directory):
    """Prompt user to change directory, list subdirs, allow selection by number or path."""
    print(f"\nCurrent Directory: {current_directory}")
    subdirs = [os.path.join(current_directory, d) for d in os.listdir(current_directory)
               if os.path.isdir(os.path.join(current_directory, d))]
    for idx, subdir in enumerate(subdirs, 1):
        print(f"{idx}) {subdir}")
    print("0) Return to Default Directory")
    new_dir = input("\nEnter new directory path or select by number: ").strip()
    if new_dir == '0':
        print(f"\n>>> Directory changed to Default: {default_directory}\n")
        return default_directory
    if new_dir.isdigit():
        index = int(new_dir) - 1
        if 0 <= index < len(subdirs):
            print(f"\n>>> Directory changed to: {subdirs[index]}\n")
            return subdirs[index]
        print("\n>>> Invalid selection. Please try again.\n")
        return current_directory
    if os.path.isdir(new_dir):
        print(f"\n>>> Directory changed to: {new_dir}\n")
        return new_dir
    print("\n>>> Directory does not exist. Please try again.\n")
    return current_directory

# ====== CORE FUNCTIONALITY ======
def list_rom_files(directory):
    """List all files in the directory tree."""
    print(f"\n--- Listing all ROM files in {directory} ---")
    for root, _, files in os.walk(directory):
        for file in files:
            print(os.path.join(root, file))

def search_roms(directory, search):
    """Search for ROM files by name."""
    print(f"\n--- Searching for '{search}' in {directory} ---")
    for root, _, files in os.walk(directory):
        for file in files:
            if search.lower() in file.lower():
                print(os.path.join(root, file))

def process_japanese_roms(directory):
    """Find ROMs with 'japan' in the name, skip those in skip.txt, and prompt user for action."""
    print(f"\n--- Searching for Japanese ROMs in {directory} ---")
    skip_files = set()
    if os.path.exists(SKIP_FILE):
        with open(SKIP_FILE, "r") as f:
            skip_files = set(line.strip() for line in f)
    found = [os.path.join(root, file)
             for root, _, files in os.walk(directory)
             for file in files
             if "japan" in file.lower() and os.path.join(root, file) not in skip_files]
    if not found:
        print("No files found matching the criteria.")
        return
    for file in found:
        print(f"\nFound: {file}")
        while True:
            action = input("Delete (d), Tag for replacement (t), Skip (s), Quit (q): ").strip().lower()
            if action == 'd':
                os.remove(file)
                print(f"Deleted {file}")
                break
            elif action == 't':
                with open(REPLACE_FILE, "a") as rf, open(SKIP_FILE, "a") as sf:
                    rf.write(file + "\n")
                    sf.write(file + "\n")
                print(f"Tagged {file} for replacement")
                break
            elif action == 's':
                with open(SKIP_FILE, "a") as sf:
                    sf.write(file + "\n")
                print(f"Skipped {file}. Added to skip.txt")
                break
            elif action == 'q':
                print("Quitting...")
                return
            else:
                print("Invalid choice. Please enter d, t, s, or q.")

def process_all_roms_by_size(directory):
    """List all ROMs not in skip.txt, sorted by size, and prompt user for action."""
    print(f"\n--- Finding all ROMs in {directory} and listing by size ---")
    skip_files = set()
    if os.path.exists(SKIP_FILE):
        with open(SKIP_FILE, "r") as f:
            skip_files = set(line.strip() for line in f)
    rom_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            full_path = os.path.join(root, file)
            if full_path not in skip_files:
                try:
                    size = os.path.getsize(full_path)
                    rom_files.append((full_path, size))
                except OSError:
                    print(f"Could not access file: {full_path}")
    rom_files.sort(key=lambda x: x[1], reverse=True)
    if not rom_files:
        print("No ROM files found.")
        return
    for file, size in rom_files:
        print(f"\nFound: {file} ({size} bytes)")
        while True:
            action = input("Delete (d), Skip (s), Quit (q): ").strip().lower()
            if action == 'd':
                os.remove(file)
                print(f"Deleted {file}")
                break
            elif action == 's':
                with open(SKIP_FILE, "a") as sf:
                    sf.write(file + "\n")
                print(f"Skipped {file}. Added to skip.txt")
                break
            elif action == 'q':
                print("Quitting...")
                return
            else:
                print("Invalid choice. Please enter d, s, or q.")
def reset_lists(default_directory):
    """Reset skip.txt and replace.txt files, creating them if they do not exist."""
    reset_choice = input("\nWhich files do you want to reset? Type (s)kip, (r)eplace, (b)oth, (q)uit: ").strip().lower()
    if reset_choice in ('s', 'skip'):
        open(SKIP_FILE, 'w').close()
        print(f"\n>>> {SKIP_FILE} has been reset.\n")
    elif reset_choice in ('r', 'replace'):
        open(REPLACE_FILE, 'w').close()
        print(f"\n>>> {REPLACE_FILE} has been reset.\n")
    elif reset_choice in ('b', 'both'):
        open(SKIP_FILE, 'w').close()
        open(REPLACE_FILE, 'w').close()
        print(f"\n>>> {SKIP_FILE} and {REPLACE_FILE} have been reset or created.\n")
    elif reset_choice in ('q', 'quit', '0'):
        print("\n>>> Reset operation cancelled.\n")
    else:
        print("\n>>> Invalid choice. Please try again.\n")

# ====== MAIN LOOP ======
if __name__ == "__main__":
    current_directory = DEFAULT_DIRECTORY
    default_directory = DEFAULT_DIRECTORY
    while True:
        main_menu(current_directory)
        choice = input("Enter your choice: ").strip().lower()
        if choice == '01':
            current_directory = default_directory
            print(f"\n>>> Directory changed to Default: {default_directory}\n")
        elif choice == '1':
            current_directory = change_directory(current_directory, default_directory)
        elif choice == '2':
            list_rom_files(current_directory)
        elif choice == '3':
            search = input("Search: ").strip()
            search_roms(current_directory, search)
        elif choice == '4':
            process_japanese_roms(current_directory)
        elif choice == '5':
            process_all_roms_by_size(current_directory)
        elif choice == '6':
            reset_lists(default_directory)
        elif choice in ['0', 'q']:
            print("Exiting...\n")
            break
        else:
            print("Invalid choice. Please try again.")
