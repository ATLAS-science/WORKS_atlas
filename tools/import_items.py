#!/usr/bin/env python3
"""Write the data of this workshop atlas from its two source tables.

  data/sources/editions.tsv  one row per edition: n, year, own number, host conference, dates, place, web
  data/sources/items.tsv     one row per programme item: year, kind, title, people, source

kind: paper, keynote, invited, panel, talk or session (a session line lists its chairs).
people: "Name#dblp-id" separated by ";" ("Name#" when dblp has no single person of that name);
        a role in square brackets after the name: "Name [moderator]#dblp-id".
source: where the item was read (a dblp key, a DOI, or the page of the programme).

Writes data/programs/<id><year>.txt, data/workshops.yaml and the dblp ids at the end of data/people.yaml.
Run: python3 tools/import_items.py   (then tools/check_atlas.py and tools/build_atlas.py)
"""
import collections, csv, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"
sys.path.insert(0, str(REPO / "tools"))
import yaml  # noqa: E402
from atlas_lib import name_key  # noqa: E402

MARK = "# dblp ids, written by tools/import_items.py (do not edit by hand below this line)"
HOSTS = {"hpdc": "HPDC (ACM International Symposium on High-Performance Parallel and Distributed Computing)",
         "cluster": "CLUSTER (IEEE International Conference on Cluster Computing)",
         "europar": "Euro-Par (International European Conference on Parallel and Distributed Computing)",
         "icpe": "ICPE (ACM/SPEC International Conference on Performance Engineering)",
         "icdcs": "ICDCS (IEEE International Conference on Distributed Computing Systems)",
         "sc": "SC (International Conference for High Performance Computing, Networking, Storage and Analysis)",
         "icac": "ICAC (International Conference on Autonomic Computing)",
         "ics": "ICS (ACM International Conference on Supercomputing)",
         "dsn": "DSN (IEEE/IFIP International Conference on Dependable Systems and Networks)"}
ROLE = re.compile(r"\s*\[([a-z ]+)\]$")
PREFIX = {"paper": "", "keynote": "@keynote ", "invited": "@invited ", "panel": "@panel ", "talk": "@talk ", "session": "@session "}


def code(pid):
    return "Dblp" + "".join("abcdefghij"[int(c)] if c.isdigit() else "x" if c == "/" else "y" if c == "-" else c
                   for c in pid.lower() if c.isalnum() or c in "/-")


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [r for r in csv.reader(f, delimiter="\t") if r and not r[0].startswith("#")][1:]


def main():
    cfg = yaml.safe_load((DATA / "atlas.yaml").read_text(encoding="utf-8"))
    wid, short = cfg["id"], cfg["short"].split(" (")[0]
    eds = rows(DATA / "sources" / "editions.tsv")
    items = collections.defaultdict(list)
    for r in rows(DATA / "sources" / "items.tsv"):
        items[int(r[0])].append(r)
    spell = collections.defaultdict(collections.Counter)
    for its in items.values():
        for r in its:
            for a in r[3].split(";"):
                n, _, p = a.rpartition("#")
                if p:
                    spell[p][ROLE.sub("", n)] += 1
    main_name = {p: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for p, c in spell.items()}
    pid_of = {}

    def person(a):
        n, _, p = a.rpartition("#")
        m = ROLE.search(n)
        n, role = ROLE.sub("", n), (f" [{m.group(1)}]" if m else "")
        if not p:
            return n + role
        full = f"{main_name[p]} {code(p)}"
        pid_of[full] = p
        return f"{n} {{{full}}}{role}"
    progs = DATA / "programs"
    progs.mkdir(parents=True, exist_ok=True)
    for old in progs.glob("*.txt"):
        old.unlink()
    out = []
    for n, year, num, host, dates, place, web in eds:
        year, num = int(year), int(num)
        its = items.get(year, [])
        prog = ""
        if its:
            prog = f"{wid}{year}.txt"
            kinds = []
            for r in its:
                s = r[4]
                k = ("dblp (" + s[5:].rsplit("/", 1)[0] + ")" if s.startswith("dblp:") else
                     "Crossref (DOI " + s[9:].rsplit(".", 1)[0] + ")" if s.startswith("crossref:") else
                     s.split("/proceedings/")[0] + " (programme pages)" if "supercomputing.org" in s else s)
                if k not in kinds:
                    kinds.append(k)
            head = [f"# {short} {year} ({ordinal(num)} {short}), held with {host.upper()} {year}",
                    "# source: " + "; ".join(kinds) + " (see the last field of each row in data/sources/items.tsv)",
                    "# Made by tools/import_items.py from data/sources/items.tsv; dblp XML dump of 2026-12-04, read 2026-12-20."]
            if not any(r[1] == "session" for r in its):
                head.append("# GAP: no sessions or session chairs yet.")
            body = [f"{PREFIX[r[1]]}{r[2].replace('|', '/')} | " + "; ".join(person(a) for a in r[3].split(";") if a) for r in its]
            (progs / prog).write_text("\n".join(head + body) + "\n", encoding="utf-8")
        out.append("- {n: %s, year: %d, dates: \"%s\", place: \"%s\", web: \"%s\", program: \"%s\", checked: %s, host: %s}   # %s %s"
                   % (n, year, dates, place, web, prog, "true" if dates and its else "false", host, ordinal(num), short))
    head = [f"# All {short} workshops. Each was held together with a bigger conference (host): "
            + ", ".join(f"{k} = {v}" for k, v in HOSTS.items() if any(e[3] == k for e in eds)) + ".",
            "# In the joint atlas of all conferences the galaxy of this workshop lies partly inside each host galaxy,",
            "# as much as its share of the editions held there.",
            "#",
            "# n        entry number here (1, 2, 3...); the workshop's own number is in the comment",
            "# year     year it took place",
            "# dates    dates of the workshop",
            "# place    city and country: the place of the host conference that year",
            "# web      the record of the proceedings (dblp page or DOI) or the programme page",
            "# program  the file in data/programs/ with its papers (\"\" = not found yet)",
            "# checked  true when the dates were read and the papers are in",
            "# host     the conference it was held together with that year",
            "# Made by tools/import_items.py from data/sources/editions.tsv.", ""]
    (DATA / "workshops.yaml").write_text("\n".join(head + out) + "\n", encoding="utf-8")
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else (
        "# Our own checked decisions about people. Read by tools/build_atlas.py.\n"
        "# Almost every person here is a dblp person (tools/import_items.py writes the dblp id of every\n"
        "# author), so write here only what dblp gets wrong.\n#\n"
        "# same:      these ids are ONE person\n# different: these ids are DIFFERENT people\n"
        "# info:      extra facts for one person\n\nsame: []\ndifferent: []\ninfo:\n")
    body = [f"  - {{id: {name_key(full)}, dblp: \"{pid}\"}}" for full, pid in sorted(pid_of.items(), key=lambda x: name_key(x[0]))]
    path.write_text(text.split(MARK)[0].rstrip() + "\n" + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{wid}: {sum(1 for e in eds if items.get(int(e[1])))} of {len(eds)} editions with a programme, "
          f"{sum(len(v) for v in items.values())} items, {len(pid_of)} dblp people")


if __name__ == "__main__":
    main()
