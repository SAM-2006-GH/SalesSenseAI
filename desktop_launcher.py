
import os
import sys
import time
import subprocess
import urllib.request
import webview

if getattr(sys, "frozen", False):
    PROJECT_DIR = os.path.abspath(
        os.path.join(os.path.dirname(sys.executable), "..", "..")
    )
    PYTHON_EXE = os.path.join(
        PROJECT_DIR, "venv", "Scripts", "python.exe"
    )
else:
    PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
    PYTHON_EXE = sys.executable

APP_FILE = os.path.join(PROJECT_DIR, "app.py")
URL = "http://127.0.0.1:8501"
HEALTH_URL = URL + "/_stcore/health"

server_process = None


def server_ready():
    try:
        response = urllib.request.urlopen(HEALTH_URL, timeout=2)
        return response.status == 200
    except Exception:
        return False


try:
    # Reuse an existing server instead of starting another one.
    if not server_ready():
         server_process = subprocess.Popen(
         [
        PYTHON_EXE,
        "-m", "streamlit",
        "run", APP_FILE,
        "--server.headless=true",
        "--server.port=8501",
        "--server.address=127.0.0.1",
        "--server.fileWatcherType=none",
        ],
    cwd=PROJECT_DIR,
    creationflags=subprocess.CREATE_NO_WINDOW,
)


    for _ in range(60):
            if server_process.poll() is not None:
                raise RuntimeError("Streamlit stopped unexpectedly.")

            if server_ready():
                break

            time.sleep(1)
    else:
            raise RuntimeError("Streamlit server did not start.")

    webview.create_window(
        "SalesSense AI",
        URL,
        width=1400,
        height=900,
        min_size=(1000, 650)
    )

    webview.start()

finally:
    if server_process and server_process.poll() is None:
        server_process.terminate()
        server_process.wait(timeout=10)
