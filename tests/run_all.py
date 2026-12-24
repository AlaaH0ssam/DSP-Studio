"""Run every test script and print a short summary:  python tests/run_all.py"""
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == "__main__":
    summary = []
    for path in sorted(glob.glob(os.path.join(HERE, "test_task*.py"))):
        name = os.path.basename(path)
        print(f"\n========== {name} ==========", flush=True)
        run = subprocess.run([sys.executable, path], capture_output=True, text=True)
        print(run.stdout + run.stderr)
        ok = run.returncode == 0 and "passed" in run.stdout and "failed" not in run.stdout
        summary.append((name, ok))

    print("========== Summary ==========")
    for name, ok in summary:
        print(f"{name}: {'PASSED' if ok else 'FAILED'}")
    sys.exit(0 if all(ok for _, ok in summary) else 1)
