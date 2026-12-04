"""
Clean up duplicate and unnecessary files before Railway deployment
"""
import os
import shutil

# Files to KEEP (essential)
KEEP_FILES = {
    'README.md',  # Main project documentation
    'LICENSE',  # Copyright
    'COPYRIGHT_NOTICE.md',  # Copyright info
}

# Files to KEEP (deployment)
KEEP_DEPLOYMENT = {
    'requirements.txt',
    'runtime.txt',
    'render.yaml',
    'build.sh',
    'init_db.py',
    'fix_database.py',
    'fix_roles_display_name.py',
}

def cleanup():
    """Remove duplicate and unnecessary files"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    removed_count = 0
    
    # Remove all other .md files except essential ones
    print("🗑️  Removing duplicate documentation files...")
    for file in os.listdir(base_dir):
        if file.endswith('.md') and file not in KEEP_FILES:
            filepath = os.path.join(base_dir, file)
            try:
                os.remove(filepath)
                print(f"  ✓ Removed: {file}")
                removed_count += 1
            except Exception as e:
                print(f"  ✗ Failed to remove {file}: {e}")
    
    # Remove test scripts
    print("\n🗑️  Removing test scripts...")
    test_patterns = ['test_', 'create_test_', 'setup_']
    for file in os.listdir(base_dir):
        if file.endswith('.py') and any(file.startswith(p) for p in test_patterns):
            filepath = os.path.join(base_dir, file)
            try:
                os.remove(filepath)
                print(f"  ✓ Removed: {file}")
                removed_count += 1
            except Exception as e:
                print(f"  ✗ Failed to remove {file}: {e}")
    
    # Remove duplicate create/fix scripts (keep only essential ones)
    print("\n🗑️  Removing duplicate setup scripts...")
    remove_scripts = [
        'create_admin.py',
        'create_admin_local.py',
        'create_sports_incharge.py',
        'create_finance_tables.py',
        'fix_admin_permissions.py',
        'fix_sports_password.py',
        'test_email.py',
    ]
    
    for file in remove_scripts:
        filepath = os.path.join(base_dir, file)
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
                print(f"  ✓ Removed: {file}")
                removed_count += 1
            except Exception as e:
                print(f"  ✗ Failed to remove {file}: {e}")
    
    print(f"\n✅ Cleanup complete! Removed {removed_count} files")
    print("\n📁 Kept essential files:")
    print("  - README.md (main documentation)")
    print("  - LICENSE & COPYRIGHT_NOTICE.md")
    print("  - requirements.txt, runtime.txt, build.sh")
    print("  - init_db.py, fix_database.py, fix_roles_display_name.py")
    print("  - All app code (app/, migrations/, etc.)")

if __name__ == '__main__':
    print("="*60)
    print("🧹 PROJECT CLEANUP")
    print("="*60)
    cleanup()
