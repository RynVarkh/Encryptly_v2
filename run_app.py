import os
import sys
import shutil
import threading
import time
import socket
import webview
from pathlib import Path
import traceback

# -----------------------------------------------------------------------------
# 1. Environment Setup (Frozen vs Dev)
# -----------------------------------------------------------------------------
if getattr(sys, 'frozen', False):
    # Running as PyInstaller Bundle
    BASE_DIR = sys._MEIPASS
    IS_FROZEN = True
else:
    # Running as script
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    IS_FROZEN = False

# Add BASE_DIR/Encryptly to sys.path so we can import the Django project
sys.path.insert(0, os.path.join(BASE_DIR, 'Encryptly'))

# -----------------------------------------------------------------------------
# 2. Configuration & Persistence
# -----------------------------------------------------------------------------
APP_NAME = 'Encryptly'
HOST = '127.0.0.1'
START_PORT = 8000

# Persistent user data directory
USER_DATA_DIR = Path.home() / '.local' / 'share' / APP_NAME
DB_FILE = USER_DATA_DIR / 'db.sqlite3'
ERROR_LOG_FILE = USER_DATA_DIR / 'err.log'

# Ensure directories exist
USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Paths inside bundle
BUNDLED_DB = os.path.join(BASE_DIR, 'db.sqlite3')
TEMPLATES_DIR = os.path.join(BASE_DIR, 'Encryptly', 'PassGen', 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'Encryptly', 'PassGen', 'static')

def setup_persistence():
    """Ensure DB exists in user data."""
    try:
        if not DB_FILE.exists() and os.path.exists(BUNDLED_DB):
            shutil.copy2(BUNDLED_DB, DB_FILE)
        # Set environment variable for Django settings
        os.environ['DATABASE_PATH'] = str(DB_FILE)
    except Exception:
        with open(ERROR_LOG_FILE, 'a') as f:
            f.write(traceback.format_exc() + "\n")

# -----------------------------------------------------------------------------
# 3. Network Utilities
# -----------------------------------------------------------------------------
def get_free_port(start_port=8000):
    port = start_port
    while port < 65535:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex((HOST, port)) != 0:
                return port
            port += 1
    return start_port

def wait_for_server(url, timeout=10):
    import urllib.request
    start = time.time()
    while time.time() - start < timeout:
        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False

# -----------------------------------------------------------------------------
# 4. Django Runner (Threaded)
# -----------------------------------------------------------------------------
def run_django_thread(port):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Encryptly.settings')
    os.environ['DEBUG'] = 'False'  # force production mode

    # Include template/static paths for collectstatic if needed
    os.environ['TEMPLATES_DIR'] = TEMPLATES_DIR
    os.environ['STATIC_DIR'] = STATIC_DIR

    try:
        from django.core.management import execute_from_command_line
        args = [
            'manage.py',
            'runserver',
            f'{HOST}:{port}',
            '--noreload',
            '--insecure'
        ]
        execute_from_command_line(args)
    except Exception:
        with open(ERROR_LOG_FILE, 'a') as f:
            f.write("Django crashed:\n")
            f.write(traceback.format_exc() + "\n")

# -----------------------------------------------------------------------------
# 5. Main Execution
# -----------------------------------------------------------------------------
def main():
    setup_persistence()

    port = get_free_port(START_PORT)
    server_url = f'http://{HOST}:{port}'

    # Start Django in background thread
    t = threading.Thread(target=run_django_thread, args=(port,))
    t.daemon = True
    t.start()

    # Wait for server
    if not wait_for_server(server_url):
        html = "<h1>Failed to start Encryptly Server</h1><p>Check logs: ~/.local/share/Encryptly/err.log</p>"
        webview.create_window("Error", html=html, width=600, height=300)
        webview.start()
        sys.exit(1)

    # Launch GUI
    webview.create_window(
        APP_NAME,
        server_url,
        width=1100,
        height=800,
        maximized=True,
        resizable=True,
        text_select=False
    )
    webview.start(debug=False)

if __name__ == '__main__':
    try:
        main()
    except Exception:
        with open(ERROR_LOG_FILE, 'a') as f:
            f.write("Main crashed:\n")
            f.write(traceback.format_exc() + "\n")
