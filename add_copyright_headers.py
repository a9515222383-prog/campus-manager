"""
Script to Add Copyright Headers to All Python Files
Copyright (c) 2024 Chowdary. All Rights Reserved.
"""

import os
from pathlib import Path

# Copyright header to add
COPYRIGHT_HEADER = '''"""
Hostel Management System (HostelOS)
Copyright (c) 2024 Chowdary. All Rights Reserved.

This software is proprietary and confidential.
Unauthorized copying, modification, distribution, or use
is strictly prohibited without explicit written permission.

For licensing inquiries: [your-email@example.com]
"""

'''

def has_copyright(filepath):
    """Check if file already has copyright notice"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read(500)  # Check first 500 chars
            return 'Copyright' in content and 'Chowdary' in content
    except:
        return True  # Skip files that can't be read

def add_copyright_header(filepath):
    """Add copyright header to a Python file"""
    try:
        # Read existing content
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already has copyright
        if has_copyright(filepath):
            return False, "Already has copyright"
        
        # Add header
        new_content = COPYRIGHT_HEADER + content
        
        # Write back
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return True, "Copyright added"
    except Exception as e:
        return False, f"Error: {str(e)}"

def process_directory(directory):
    """Process all Python files in directory"""
    directory = Path(directory)
    
    # Exclude certain directories
    exclude_dirs = {'venv', 'env', '__pycache__', 'migrations', 'instance', '.git', 'node_modules'}
    
    files_processed = 0
    files_updated = 0
    files_skipped = 0
    
    print("=" * 70)
    print("Adding Copyright Headers to Python Files")
    print("=" * 70)
    print()
    
    # Find all Python files
    for py_file in directory.rglob('*.py'):
        # Skip excluded directories
        if any(excluded in py_file.parts for excluded in exclude_dirs):
            continue
        
        files_processed += 1
        relative_path = py_file.relative_to(directory)
        
        success, message = add_copyright_header(py_file)
        
        if success:
            files_updated += 1
            print(f"✓ {relative_path} - {message}")
        else:
            files_skipped += 1
            if "Already has copyright" in message:
                print(f"- {relative_path} - {message}")
            else:
                print(f"✗ {relative_path} - {message}")
    
    # Summary
    print()
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Total files processed: {files_processed}")
    print(f"Files updated: {files_updated}")
    print(f"Files skipped: {files_skipped}")
    print()
    
    if files_updated > 0:
        print("✓ Copyright headers added successfully!")
    else:
        print("- No files needed updating (all already have copyright notices)")
    
    print()
    print("IMPORTANT: Update [your-email@example.com] with your actual email!")
    print("=" * 70)

if __name__ == '__main__':
    # Get current directory
    current_dir = os.getcwd()
    
    print()
    print("This script will add copyright headers to all Python files.")
    print(f"Directory: {current_dir}")
    print()
    
    # Confirm
    response = input("Do you want to continue? (yes/no): ").lower().strip()
    
    if response in ['yes', 'y']:
        process_directory(current_dir)
    else:
        print("Cancelled.")
