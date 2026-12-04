web: python fix_database.py || true; python fix_roles_display_name.py || true; gunicorn -w 4 -b 0.0.0.0:$PORT "app:create_app('production')" --timeout 120 --log-level info
