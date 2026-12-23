import subprocess
import tempfile
import time
from contextlib import contextmanager


@contextmanager
def server(command, asks):
    running = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            if not subprocess.run(asks + ["select 1"], capture_output=True).returncode:
                break
            time.sleep(0.2)
        else:
            raise SystemExit("The database did not start")
        yield lambda query: subprocess.run(asks + [query], capture_output=True, text=True, check=True).stdout.splitlines()
    finally:
        running.terminate()
        running.wait(20)


@contextmanager
def postgres_server():
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["initdb", "-D", f"{folder}/data", "-U", "test", "--locale=ar_EG.UTF-8", "-E", "UTF8", "-A", "trust", "--no-sync"], capture_output=True, check=True)
        with server(["postgres", "-D", f"{folder}/data", "-k", folder, "-h", ""], ["psql", "-h", folder, "-U", "test", "postgres", "-qAt", "-c"]) as query:
            yield query


@contextmanager
def mariadb_server():
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["mariadb-install-db", "--no-defaults", f"--datadir={folder}/data", "--auth-root-authentication-method=normal", "--skip-test-db", "--innodb-log-file-size=8M"], capture_output=True, check=True)
        command = ["mariadbd", "--no-defaults", f"--datadir={folder}/data", f"--socket={folder}/s", "--skip-networking", f"--pid-file={folder}/p", "--innodb-log-file-size=8M"]
        with server(command, ["mariadb", "--no-defaults", "-S", f"{folder}/s", "-u", "root", "--default-character-set=utf8mb4", "-BN", "-e"]) as query:
            yield query
