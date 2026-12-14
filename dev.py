"""Start the backend and frontend development servers together."""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "application" / "server" / "backend"
FRONTEND = ROOT / "frontend"
PYTHON = ROOT / ".venv" / "bin" / "python"


def main() -> int:
    if not PYTHON.is_file():
        print("Create .venv and install backend dependencies first; see DEVELOPMENT.md.", file=sys.stderr)
        return 1
    if not (FRONTEND / "node_modules" / ".bin" / "vite").is_file():
        print("Install frontend dependencies first: cd frontend && npm ci", file=sys.stderr)
        return 1

    processes: list[subprocess.Popen] = []
    try:
        processes.append(subprocess.Popen(
            [str(PYTHON), "-m", "uvicorn", "api.main:app", "--reload"],
            cwd=BACKEND, start_new_session=True,
        ))
        processes.append(subprocess.Popen(
            ["npm", "run", "dev"], cwd=FRONTEND, start_new_session=True,
        ))
        print("Starting backend and frontend. Press Ctrl+C to stop both.", flush=True)
        while True:
            for name, process in zip(("Backend", "Frontend"), processes):
                code = process.poll()
                if code is not None:
                    print(f"{name} exited with code {code}; stopping the other server.", file=sys.stderr)
                    return code if code != 0 else 1
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping development servers...", flush=True)
        return 0
    except OSError as error:
        print(f"Could not start development servers: {error}", file=sys.stderr)
        return 1
    finally:
        for process in processes:
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()


if __name__ == "__main__":
    raise SystemExit(main())
