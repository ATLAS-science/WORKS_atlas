# WORKS Authors Atlas

**Open the atlas: https://atlas-science.github.io/WORKS_atlas/**

A map of the people of **WORKS, the Workshop on Workflows in Support of Large-Scale Science**: a workshop on scientific workflows: chains of computing steps that run large scientific analyses automatically.

- Every circle is a person who wrote a paper or gave a talk at WORKS.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's WORKS papers and co-authors.
Type a name or a word of a title in the search box.

## A workshop with several hosts

WORKS has its own organizers and programme committee, but it always met together with a bigger
conference (its *host*). It began in 2006 with HPDC in Paris, met with HPDC again in 2007, and has met with SC every year since 2008.

| Host | Conference | Years |
|---|---|---|
| HPDC | The ACM International Symposium on High-Performance Parallel and Distributed Computing | 2006-2007 |
| SC | The International Conference for High Performance Computing, Networking, Storage and Analysis | 2008-2025 |

In the [joint atlas of all conferences](https://zebozebo702.github.io/Atlas_Science/) the WORKS galaxy
lies partly inside each host galaxy that is already in the joint atlas, as much as its share of the editions
held there.

## What is inside

The papers of every edition that could be found (see `data/workshops.yaml`). The exact numbers of the current
build are in [`data/stats.json`](data/stats.json).

- **Papers** come from dblp (the dblp XML dump), from the ACM and IEEE records in Crossref for the books
  that dblp does not list, and from the SC programme pages (https://sc22.supercomputing.org/ and later years).
- **Talks**: keynotes, invited talks and panels are shown with a label and counted apart from the papers.
  A one- or two-page text by one author in the proceedings is a keynote (when it opens the book) or an
  invited talk.
- **Not complete yet**: the papers of 2012 (its record of the proceedings could not be read yet), the keynotes of most years, and the sessions and session chairs.

## Files

| File | What it is |
|---|---|
| `data/sources/editions.tsv` | one row per edition: year, own number, host, dates, place, record of the proceedings |
| `data/sources/items.tsv` | one row per paper or talk: year, kind, title, people (with their dblp ids), source |
| `data/programs/*.txt` | the programme of each year, written by `tools/import_items.py` |
| `data/workshops.yaml` | the list of editions, written by `tools/import_items.py` |
| `data/people.yaml` | our own decisions about people, and the dblp ids |
| `docs/` | the web page (GitHub Pages) |

Build: `python3 tools/import_items.py && python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
The tools and the page are the same in every conference atlas: see [CONFERENCE-ATLAS.md](CONFERENCE-ATLAS.md).

Corrections are welcome: use the button "Suggestions & corrections" on the atlas page.
