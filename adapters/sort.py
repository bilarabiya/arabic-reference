import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path.insert(0, str(HERE / "sort/examples"))


def lines(command, words, **env):
    done = subprocess.run(command, input="\n".join(words) + "\n", capture_output=True, text=True, check=True, env={**os.environ, **env})
    return done.stdout.splitlines()


@contextmanager
def example():
    from sorting import order

    yield lambda mode, language, words: order(words, value=mode == "value", names=mode == "names") if language == "ar" else None


@contextmanager
def codes():
    yield lambda mode, language, words: sorted(words) if mode == "list" else None


@contextmanager
def coreutils():
    yield lambda mode, language, words: lines(["sort"], words, LC_ALL="ar_EG.UTF-8") if mode != "value" and language == "ar" else None


@contextmanager
def ls():
    def answer(mode, language, words):
        if language != "ar":
            return None
        with tempfile.TemporaryDirectory() as folder:
            for word in words:
                Path(folder, word).touch()
            return lines(["ls", "-N", *(["-v"] if mode == "value" else []), folder], [], LC_ALL="ar_EG.UTF-8")

    yield answer


@contextmanager
def php():
    code = '$a = explode("\\n", trim(stream_get_contents(STDIN))); $argv[1] == "value" ? natsort($a) : sort($a); echo implode("\\n", $a), "\\n";'
    yield lambda mode, language, words: lines(["php", "-r", code, "--", mode], words) if mode != "names" else None


@contextmanager
def perl():
    code = 'chomp(my @a = <STDIN>); print "$_\\n" for Unicode::Collate::Locale->new(locale => shift)->sort(@a)'
    yield lambda mode, language, words: lines(["perl", "-CS", "-MUnicode::Collate::Locale", "-e", code, language], words) if mode != "value" else None


@contextmanager
def sqlite():
    base = sqlite3.connect(":memory:")
    base.execute("create table names (name text)")

    def answer(mode, language, words):
        if mode != "list":
            return None
        base.execute("delete from names")
        base.executemany("insert into names values (?)", [(word,) for word in words])
        return [name for name, in base.execute("select name from names order by name")]

    yield answer


@contextmanager
def server(command, folder, asks):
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


def quoted(words):
    return ",".join(f"('{word}')" for word in words)


@contextmanager
def postgres(kind):
    known = {
        "icu": {("list", "ar"): "ar-x-icu", ("list", "fa"): "fa-x-icu", ("value", "ar"): "by_value", ("names", "ar"): "by_name"},
        "system": {("list", "ar"): "default", ("names", "ar"): "default"},
    }[kind]
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["initdb", "-D", f"{folder}/data", "-U", "test", "--locale=ar_EG.UTF-8", "-E", "UTF8", "-A", "trust", "--no-sync"], capture_output=True, check=True)
        with server(["postgres", "-D", f"{folder}/data", "-k", folder, "-h", ""], folder, ["psql", "-h", folder, "-U", "test", "postgres", "-qAt", "-c"]) as query:
            query("create collation by_value (provider = icu, locale = 'ar-u-kn')")
            query("create collation by_name (provider = icu, locale = 'ar-u-ka-shifted')")

            def answer(mode, language, words):
                name = known.get((mode, language))
                return name and query(f'select v from (values {quoted(words)}) as names (v) order by v collate "{name}"')

            yield answer


@contextmanager
def mariadb():
    known = {"ar": "utf8mb4_uca1400_ai_ci", "fa": "utf8mb4_uca1400_persian_ai_ci"}
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["mariadb-install-db", "--no-defaults", f"--datadir={folder}/data", "--auth-root-authentication-method=normal", "--skip-test-db", "--innodb-log-file-size=8M"], capture_output=True, check=True)
        command = ["mariadbd", "--no-defaults", f"--datadir={folder}/data", f"--socket={folder}/s", "--skip-networking", f"--pid-file={folder}/p", "--innodb-log-file-size=8M"]
        with server(command, folder, ["mariadb", "--no-defaults", "-S", f"{folder}/s", "-u", "root", "--default-character-set=utf8mb4", "-BN", "-e"]) as query:
            query("create database test; create table test.names (n int auto_increment primary key, v varchar(80)) character set utf8mb4")

            def answer(mode, language, words):
                if mode == "names" or (mode, language) == ("value", "fa"):
                    return None
                by = "natural_sort_key(v)" if mode == "value" else "v"
                return query(f"truncate test.names; insert into test.names (v) values {quoted(words)}; select v from test.names order by {by} collate {known[language]}")

            yield answer


PROGRAMS = {
    "example": example,
    "codes": codes,
    "coreutils": coreutils,
    "ls": ls,
    "php": php,
    "perl": perl,
    "sqlite": sqlite,
    "postgres": lambda: postgres("icu"),
    "postgres-system": lambda: postgres("system"),
    "mariadb": mariadb,
}

if __name__ == "__main__":
    with PROGRAMS[sys.argv[1]]() as answer:
        for line in sys.stdin:
            question = json.loads(line)
            print(json.dumps(answer(question["mode"], question["language"], question["list"])))
