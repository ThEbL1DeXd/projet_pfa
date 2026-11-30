import subprocess
import sys


def test_check_env_passe():
    r = subprocess.run([sys.executable, "scripts/check_env.py"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
