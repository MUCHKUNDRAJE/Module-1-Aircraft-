import os
import sys
import subprocess
import venv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_DIR = os.path.join(BASE_DIR, ".venv")

def get_venv_executable(name: str) -> str:
    if sys.platform == "win32":
        return os.path.join(VENV_DIR, "Scripts", f"{name}.exe")
    else:
        return os.path.join(VENV_DIR, "bin", name)

def main():
    print("\n=======================================================")
    print(" ✈️ Aircraft Manual Search App - Instant Launcher")
    print("=======================================================\n")

    python_exe = get_venv_executable("python")
    streamlit_exe = get_venv_executable("streamlit")

    # Step 1: Create virtual environment if missing
    if not os.path.exists(VENV_DIR):
        print("[+] Virtual environment (.venv) not found. Creating .venv...")
        venv.create(VENV_DIR, with_pip=True)
        print("[✔] Virtual environment created successfully.\n")

    # Step 2: Install/verify requirements
    req_file = os.path.join(BASE_DIR, "requirements.txt")
    if os.path.exists(req_file):
        print("[+] Verifying and installing required packages from requirements.txt...")
        subprocess.run([python_exe, "-m", "pip", "install", "-q", "-r", req_file], check=True)
        print("[✔] All dependencies are ready.\n")

    # Step 3: Launch Streamlit App
    app_file = os.path.join(BASE_DIR, "streamlit_app.py")
    print("[+] Launching Streamlit application...\n")
    try:
        subprocess.run([streamlit_exe, "run", app_file])
    except KeyboardInterrupt:
        print("\n[!] Application stopped by user.")

if __name__ == "__main__":
    main()
