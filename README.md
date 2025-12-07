# Encryptly - Desktop Password Manager

Encryptly is a secure, local-first password manager built with **Django** and **PyWebView**. It combines the robustness of a full-stack Django application with the convenience of a native desktop interface. Designed for Arch Linux, it runs as a lightweight native app using WebKitGTK.

![Status](https://img.shields.io/badge/Status-Stable-success)
![Platform](https://img.shields.io/badge/Platform-Arch_Linux-blue)
![Python](https://img.shields.io/badge/Python-3.13-yellow)

---

## 🚀 Features

*   **Offline Functionality**: Your passwords never leave your device. The database (`db.sqlite3`) is stored locally in your home directory.
*   **Modern UI**: Beautiful, dark-themed interface built with TailwindCSS.
*   **Strong Encryption**: Uses Django's battle-tested PBKDF2 hashing for storage.
*   **Password Generator**: Built-in tool to generate strong, customizable passwords.
*   **Desktop Integration**: Single-binary application with system menu shortcuts and native window management.

---

## 🛠️ Prerequisites

Before you begin, ensure your Arch Linux system has the necessary base-devel tools and system libraries installed.

### 1. System Dependencies
Install Python, Poetry, and the WebKitGTK runtime (required for the GUI).

```bash
sudo pacman -Syu
sudo pacman -S python python-pip webkit2gtk base-devel git
```

### 2. Install Poetry
We use Poetry for dependency management to ensure a clean, reproducible environment.

```bash
curl -sSL https://install.python-poetry.org | python3 -
# Add poetry to your PATH if not already there
export PATH="$HOME/.local/bin:$PATH"
```

---

## 📥 Installation & Setup

Follow these steps to clone, build, and run Encryptly from source.

### 1. Clone the Repository
```bash
git clone https://github.com/RynVarkh/Encryptly.git
cd Encryptly
```

### 2. Install Python Dependencies
Install all project requirements, including Django, PyWebView, and PyInstaller.

```bash
poetry install
```

### 3. Initialize the Database
Before running the app for the first time, you must create the initial database structure.

```bash
# Enter the poetry shell
poetry shell

# Run migrations
python Encryptly/manage.py migrate

# (Optional) Create a superuser if you want to access the Django Admin
python Encryptly/manage.py createsuperuser
```

---

## 🖥️ Development Mode

To run the application in "Dev" mode (watching for code changes):

```bash
# Basic Django Server (Web Browser access at http://127.0.0.1:8000)
python Encryptly/manage.py runserver

# OR Test the Desktop Wrapper
python run_app.py
```

---

## 📦 Building the Desktop Binary (Production)

To distribute Encryptly as a standalone single-file Linux executable, we use **PyInstaller**.

### 1. Build the Executable
Run the following command to compile the app. This packages the Python interpreter, Django, relevant libraries, and your static assets into one binary.

```bash
poetry run pyinstaller --noconsole --onefile \
    --name "Encryptly" \
    --add-data "Encryptly/PassGen/templates:Encryptly/PassGen/templates" \
    --add-data "Encryptly/PassGen/static:Encryptly/PassGen/static" \
    --add-data "Encryptly:Encryptly" \
    --add-data "db.sqlite3:." \
    --hidden-import "django.contrib.admin.apps" \
    --hidden-import "django.contrib.auth.apps" \
    --hidden-import "django.contrib.contenttypes.apps" \
    --hidden-import "django.contrib.messages.apps" \
    --hidden-import "django.contrib.staticfiles.apps" \
    --hidden-import "PassGen.apps" \
    --collect-all "django" \
    --collect-all "passgen" \
    run_app.py
```

*   **Output Location**: `dist/Encryptly`
*   **File Size**: ~90MB

### 2. Create a Desktop Launcher
To add Encryptly to your system Start Menu/Dock, create a `.desktop` file.

**Generate the Icon:**
```bash
# Ensure you have librsvg installed
sudo pacman -S librsvg

# Convert the SVG favicon to a high-res PNG for the desktop icon
rsvg-convert -w 512 -h 512 Encryptly/PassGen/static/PassGen/img/favicon.svg -o Encryptly/PassGen/static/PassGen/img/favicon.png
```

**Create the Desktop Entry:**
Create the file `~/.local/share/applications/encryptly.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Encryptly
Comment=Secure Password Manager
Exec=/absolute/path/to/Encryptly
Icon=/absolute/path/to/Encryptly/Encryptly/PassGen/static/PassGen/img/favicon.png
Terminal=false
Categories=Utility;Security;
StartupNotify=true
StartupWMClass=Encryptly
```
*(Replace `/absolute/path/to/...` with your actual directory path)*

**Apply Changes:**
```bash
update-desktop-database ~/.local/share/applications
```

---

## 📂 Data Location

When running as a compiled app, Encryptly stores your data correctly in the standard XDG data directory to ensure persistence between updates.

*   **Database**: `~/.local/share/Encryptly/db.sqlite3`
*   **Logs**: `~/.local/share/Encryptly/err.log`

If you want to backup your passwords, simply copy the `db.sqlite3` file from that location.

---

## ❓ Troubleshooting

**App won't open (Crash on start)?**
Check the error log at `~/.local/share/Encryptly/err.log`.

**"WebKit2 not available" Error?**
Ensure you installed the system dependencies:
```bash
sudo pacman -S webkit2gtk
poetry add pygobject
```

**Database resets every time I close the app?**
You likely ran an older build. The updated `run_app.py` ensures the DB is copied to `~/.local/share/Encryptly/`. Check that this folder exists and is writable.