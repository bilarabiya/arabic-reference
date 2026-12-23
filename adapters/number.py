import json
import os
import sqlite3
import subprocess
import sys
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent.parent
sys.path[:0] = [str(HERE), str(HERE / "number/examples")]

from adapters.databases import mariadb_server, postgres_server
from numbers_reader import code, read


def told(command, **env):
    done = subprocess.run(command, capture_output=True, text=True, env={**os.environ, **env})
    return False if done.returncode else done.stdout.removesuffix("\n")


def reader(ask):
    @contextmanager
    def program():
        yield lambda mode, country, given: ask(given) if mode == "read" else None

    return program


@contextmanager
def ours():
    def answer(mode, country, given):
        if mode == "read":
            return read(given, country) or False
        return code(given) or False if mode == "code" else None

    yield answer


def python(given):
    try:
        return str(float(given))
    except ValueError:
        return False


@contextmanager
def sqlite():
    base = sqlite3.connect(":memory:")
    yield lambda mode, country, given: str(base.execute("select cast(? as numeric)", (given,)).fetchone()[0]) if mode == "read" else None


@contextmanager
def postgres():
    with postgres_server() as query:

        def answer(mode, country, given):
            if mode != "read":
                return None
            try:
                return query(f"select '{given}'::numeric")[0]
            except subprocess.CalledProcessError:
                return False

        yield answer


@contextmanager
def mariadb():
    with mariadb_server() as query:

        def answer(mode, country, given):
            if mode == "read":
                return query(f"select cast('{given}' as decimal(30, 6))")[0]
            if country == "IR":
                return None
            if mode == "number":
                return query(f"select format({given}, {len(given.partition('.')[2])}, 'ar_{country}')")[0]
            if mode == "date":
                return query(f"set lc_time_names = 'ar_{country}'; select date_format('{given}', '%e %M %Y')")[0]
            return None

        yield answer


@contextmanager
def babel():
    from babel import dates, numbers, units

    def answer(mode, country, given):
        place = f"{'fa' if country == 'IR' else 'ar'}_{country}"
        native = {"locale": place, "numbering_system": "default"}
        if mode == "read":
            try:
                return str(numbers.parse_decimal(given, **native))
            except numbers.NumberFormatError:
                return False
        if mode == "number":
            return numbers.format_decimal(Decimal(given), **native)
        if mode == "percent":
            return numbers.format_percent(Decimal(given), **native)
        if mode == "money":
            return numbers.format_currency(Decimal(given), numbers.get_territory_currencies(country)[0], **native)
        if mode in ("date", "short"):
            return dates.format_date(date.fromisoformat(given), "long" if mode == "date" else "short", locale=place)
        if mode == "days":
            return units.format_unit(int(given), "duration-day", **native)
        return None

    yield answer


@contextmanager
def system():
    def answer(mode, country, given):
        if country != "EG":
            return None
        if mode == "number":
            return told(["/usr/bin/printf", f"%'.{len(given.partition('.')[2])}f", given], LC_ALL="ar_EG.UTF-8", LC_NUMERIC="ar_EG.UTF-8")
        if mode == "date":
            return told(["date", "-d", given, "+%-d %B %Y"], LC_ALL="ar_EG.UTF-8")
        return None

    yield answer


PROGRAMS = {
    "example": ours,
    "python": reader(python),
    "php": reader(lambda given: told(["php", "-r", "echo (float) $argv[1];", "--", given])),
    "perl": reader(lambda given: told(["perl", "-CSA", "-e", "print $ARGV[0] + 0", "--", given])),
    "ruby": reader(lambda given: told(["ruby", "-e", "puts ARGV[0].to_f", "--", given], LC_ALL="C.UTF-8")),
    "awk": reader(lambda given: told(["awk", "-v", f"given={given}", "BEGIN { print given + 0 }"])),
    "sqlite": sqlite,
    "postgres": postgres,
    "mariadb": mariadb,
    "babel": babel,
    "system": system,
}

if __name__ == "__main__":
    with PROGRAMS[sys.argv[1]]() as answer:
        for line in sys.stdin:
            question = json.loads(line)
            print(json.dumps(answer(question["mode"], question["country"], question["given"])))
