"""Build every Swiss national vote since 1848 from the Swissvotes dataset (Année Politique Suisse, University of Bern).

Writes data/votes.csv (one row per question) and data/tie-breaks.csv (the tie-break questions, whose
percentages mean something else, so they are kept apart).

Reads the Excel file, not the CSV: on 23 December 2026 the CSV rounded half cantons up in 76 votes
(17.5 to 5.5 became 18 to 6). The Excel file agrees with the canton-by-canton results, which this script checks.
Standard library only. Run: python3 scripts/build.py [local copy of the Excel file]
"""
import csv
import datetime as dt
import io
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "https://swissvotes.ch/page/dataset/swissvotes_dataset.xlsx"
UA = "DataHub (+https://datahub.io)"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
TYPES = {1: "Mandatory referendum", 2: "Optional referendum", 3: "Popular initiative", 4: "Direct counter-proposal"}
TIE_BREAK = 5
# The names Swissvotes uses on its English pages
AREAS = {1: "State organisation", 2: "Foreign policy", 3: "Security policy", 4: "Economy", 5: "Agriculture",
         6: "Public finance", 7: "Energy", 8: "Transport and infrastructure", 9: "Environment and living space",
         10: "Social and societal policy", 11: "Education and research", 12: "Culture, religion and media"}
HALF = {"ow", "nw", "bs", "bl", "ar", "ai"}
VOTES = ["vote_id", "date", "title_en", "title_de", "title_fr", "type", "result", "turnout_pct", "yes_pct",
         "yes_votes", "no_votes", "eligible_voters", "people_majority", "cantons_majority", "cantons_yes",
         "cantons_no", "policy_area", "other_policy_areas", "url"]
TIES = ["vote_id", "date", "title_en", "title_de", "title_fr", "turnout_pct", "initiative_pct", "initiative_votes",
        "counter_proposal_votes", "cantons_initiative", "cantons_counter_proposal", "people_preferred",
        "cantons_preferred", "decided_result", "url"]


def download():
    for attempt in range(5):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=180).read()
        except urllib.error.HTTPError:
            raise  # a refusal is a refusal
        except OSError:
            if attempt == 4:
                raise
            time.sleep(10 * (attempt + 1))


def read_sheet(blob, name):
    """Rows of one worksheet as dicts keyed by header. Numbers come back as numbers, blanks and '.' as None."""
    z = zipfile.ZipFile(io.BytesIO(blob))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    target = next(rels[s.get(R + "id")] for s in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet")
                  if s.get("name") == name)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        shared = ["".join(t.text or "" for t in si.iter(M + "t"))
                  for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    header, out = None, []
    for row in ET.fromstring(z.read("xl/" + target.lstrip("/").removeprefix("xl/"))).iter(M + "row"):
        cells = {}
        for c in row.iter(M + "c"):
            col = re.match("[A-Z]+", c.get("r")).group()
            v, kind = c.find(M + "v"), c.get("t")
            if kind == "s":
                val = shared[int(v.text)]
            elif kind == "inlineStr":
                val = "".join(t.text or "" for t in c.iter(M + "t"))
            elif v is None or v.text is None:
                val = None
            else:
                val = v.text if kind == "str" else float(v.text)
            if isinstance(val, str):
                val = val.strip()
                val = None if val in ("", ".") else val
            cells[col] = val
        if header is None:
            header = {col: v for col, v in cells.items() if v}
        elif any(v is not None for v in cells.values()):
            out.append({h: cells.get(col) for col, h in header.items()})
    return out


def num(v):
    return None if v is None else float(v)


def whole(v):
    v = num(v)
    assert v is None or v == int(v), v
    return None if v is None else int(v)


def date(v):
    if isinstance(v, str):  # Excel cannot store dates before 1900
        return dt.datetime.strptime(v, "%d.%m.%Y").date()
    return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))


def text(v):
    return re.sub(r"\s+", " ", v).strip() if v else None


def pct(v):
    return None if v is None else f"{num(v):.2f}"


def half(v):
    return None if v is None else f"{v:g}"


def write(name, header, rows):
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator="\n")
        w.writeheader()
        w.writerows({k: "" if v is None else v for k, v in r.items()} for r in rows)


def main():
    blob = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else download()
    src = read_sheet(blob, "DATA")
    need = ["anr", "datum", "titel_kurz_d", "titel_kurz_f", "titel_kurz_e", "swissvoteslink", "rechtsform", "d1e1",
            "d2e1", "d3e1", "volk", "stand", "annahme", "berecht", "bet", "volkja", "volknein", "volkja-proz",
            "kt-ja", "kt-nein"]
    missing = [c for c in need if c not in src[0]]
    assert not missing, f"columns gone from the source: {missing}"
    cantons = [c[:2] for c in src[0] if re.fullmatch("[a-z]{2}-annahme", c)]
    assert len(cantons) == 26, cantons
    votes, ties, undecided_dates, decided_dates = [], [], set(), set()
    for r in src:
        form, day = whole(r["rechtsform"]), date(r["datum"])
        people, states, result = whole(r["volk"]), whole(r["stand"]), whole(r["annahme"])
        pending = people is None
        (undecided_dates if pending else decided_dates).add(day)
        yes, no = num(r["kt-ja"]), num(r["kt-nein"])
        share = num(r["volkja-proz"])
        if pending:
            assert share is None and yes is None and result is None, r["anr"]
        else:
            # Cantons: 22 votes until 1978, 23 since Jura joined in 1979; must match the canton-by-canton results
            assert yes + no == (22 if day.year < 1979 else 23), (r["anr"], yes, no)
            won = {c for c in cantons if whole(r[c + "-annahme"]) in (1, 9)}
            assert yes == sum(0.5 if c in HALF else 1 for c in won), (r["anr"], yes)
            assert 0 <= share <= 100, r["anr"]
            assert r["bet"] is None or 0 < num(r["bet"]) <= 100, r["anr"]
        common = {"vote_id": f"{num(r['anr']):g}", "date": day.isoformat(), "title_en": text(r["titel_kurz_e"]),
                  "title_de": text(r["titel_kurz_d"]), "title_fr": text(r["titel_kurz_f"]),
                  "turnout_pct": pct(r["bet"]), "url": r["swissvoteslink"]}
        assert common["title_de"] and common["title_fr"], r["anr"]
        if form == TIE_BREAK:
            side = {8: "Counter-proposal", 9: "Initiative"}
            assert pending or result in (None, 8, 9)
            ties.append({**common, "initiative_pct": pct(share), "initiative_votes": whole(r["volkja"]),
                         "counter_proposal_votes": whole(r["volknein"]), "cantons_initiative": half(yes),
                         "cantons_counter_proposal": half(no), "people_preferred": side.get(people),
                         "cantons_preferred": side.get(states),
                         "decided_result": None if pending else "no" if result is None else "yes"})
            continue
        if not pending:
            assert (share > 50) == (people == 1), r["anr"]
            if states == 3:
                assert result == people, r["anr"]
            else:
                # A tie among the cantons is a no
                assert (yes > no) == (states == 1) and result == int(people == 1 and states == 1), r["anr"]
        areas = []
        for k in ("d1e1", "d2e1", "d3e1"):
            a = whole(r[k])
            if a is not None and AREAS[a] not in areas:
                areas.append(AREAS[a])
        votes.append({**common, "type": TYPES[form],
                      "result": "pending" if pending else "accepted" if result else "rejected", "yes_pct": pct(share),
                      "yes_votes": whole(r["volkja"]), "no_votes": whole(r["volknein"]),
                      "eligible_voters": whole(r["berecht"]),
                      "people_majority": None if pending else "yes" if people else "no",
                      "cantons_majority": None if pending else {0: "no", 1: "yes", 3: "not required"}[states],
                      "cantons_yes": half(yes), "cantons_no": half(no), "policy_area": areas[0],
                      "other_policy_areas": "; ".join(areas[1:]) or None})
    for rows in (votes, ties):
        assert len({r["vote_id"] for r in rows}) == len(rows), "vote_id repeats"
        rows.sort(key=lambda r: (r["date"], float(r["vote_id"])))
    assert votes[0]["date"] == "1848-09-12" and len(votes) >= 710, len(votes)
    assert not undecided_dates or min(undecided_dates) > max(decided_dates), "a past vote has no result"
    write("votes.csv", VOTES, votes)
    write("tie-breaks.csv", TIES, ties)
    done = [v for v in votes if v["result"] != "pending"]
    ini = [v for v in done if v["type"] == "Popular initiative"]
    print(f"{len(done)} votes decided {done[0]['date']} to {done[-1]['date']}, {len(votes) - len(done)} pending, "
          f"{len(ties)} tie-breaks; {sum(v['result'] == 'accepted' for v in ini)} of {len(ini)} popular initiatives passed")


if __name__ == "__main__":
    main()
