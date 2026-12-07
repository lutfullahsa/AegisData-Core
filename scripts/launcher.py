import os
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path


def get_project_root() -> Path:
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        if (exe_dir / "docker-compose.yml").exists():
            return exe_dir
        if (exe_dir.parent / "docker-compose.yml").exists():
            return exe_dir.parent
    return Path(__file__).resolve().parent.parent


def wait_for_gateway(url: str, timeout_sec: int = 60) -> bool:
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(1.5)
    return False


def main() -> None:
    root = get_project_root()
    os.chdir(root)

    print("====================================================")
    print("  AegisData-Core | One-Click Enterprise Launcher")
    print("====================================================")

    compose_file = root / "docker-compose.yml"
    if not compose_file.exists():
        print(f"[ERROR] docker-compose.yml not found in: {root}")
        input("Press Enter to exit...")
        sys.exit(1)

    env_file = root / ".env"
    env_example = root / ".env.example"
    if not env_file.exists() and env_example.exists():
        shutil.copyfile(env_example, env_file)
        print("[INFO] Created .env from .env.example automatically.")

    try:
        subprocess.run(
            ["docker", "info"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
    except Exception:
        print("[ERROR] Docker Desktop is not running. Please start Docker Desktop first.")
        input("Press Enter to exit...")
        sys.exit(1)

    cmd = ["docker", "compose", "-f", "docker-compose.yml"]
    services_dir = root / "services"
    services_compose = root / "docker-compose.services.yml"
    if services_compose.exists() and services_dir.exists() and any(services_dir.iterdir()):
        cmd.extend(["-f", "docker-compose.services.yml"])
        print("[INFO] Detected linked submodules. Starting Full 6-Module Mesh...")
    else:
        print("[INFO] Starting Core Infrastructure & Unified Control Plane...")

    cmd.extend(["up", "-d", "--build"])
    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("[ERROR] Failed to start containers. Check Docker logs above.")
        input("Press Enter to exit...")
        sys.exit(result.returncode)

    print("[INFO] Waiting for Zero-Trust Gateway (http://localhost/health)...")
    if wait_for_gateway("http://localhost/health", timeout_sec=60):
        print("[OK] Gateway is healthy! Opening Unified Control Plane...")
        webbrowser.open("http://localhost")
    else:
        print("[WARN] Gateway took longer than expected. Try opening http://localhost manually.")

    input("\nPress Enter to close this launcher window (containers keep running)...")


if __name__ == "__main__":
    main()
