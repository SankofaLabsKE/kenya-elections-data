#!/usr/bin/env python3
"""Apply documented corrections to the processed 2022 results.

Usage:  python scripts/fix_2022_results.py [transcription] [corrigenda] [postponed]

With no arguments every group is applied. Only the rows listed below are
rewritten, running it again changes nothing, and the checksum in each
.meta.yml is refreshed.

Sources (Kenya Gazette, Vol. CXXIV):
  No. 169, 23 Aug 2022, notices 9949-9951  governors, MPs, woman representatives
  No. 170, 24 Aug 2022, notices 9955-9956  senators, county assembly members
  No. 179,  6 Sep 2022, notices 10533-10535  corrigenda, 29 Aug postponed elections
  No. 276, 16 Dec 2022, notice 15569  by-elections held on 8 Dec
"""
import csv
import hashlib
import io
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "processed" / "2022"
GOV = "governor_results_2022.csv"
MP = "national_assembly_2022.csv"
MCA = "county_assembly_members_2022.csv"

# Column that identifies a row in each file.
KEY = {GOV: "county_name", MP: "const_code", MCA: "ward_code"}


def mp(surname, other_names, party, abbrev, votes):
    return {"surname": surname, "other_names": other_names,
            "political_party_name": party, "abbrev": abbrev,
            "votes_garnered": votes}


def governor(name, deputy, party, abbrev, votes):
    return {"county_governor": name, "deputy_county_governor": deputy,
            "political_party_name": party, "abbrev": abbrev,
            "votes_garnered": votes}


def mca(surname, other_names, party, abbrev, votes, as_printed=None):
    return {"surname": surname, "other_names": other_names, "party": party,
            "party_abbrev": abbrev, "votes": votes, "status": "Elected",
            "party_as_printed": as_printed or party}


UDA = ("United Democratic Alliance", "UDA")
ODM = ("Orange Democratic Movement", "ODM")
KUP = ("Kenya Union Party", "KUP")
WDM_K = ("Wiper Democratic Movement-Kenya", "WDM-K")

FIXES = {
    # Processed value differs from what the gazette prints.
    "transcription": {
        GOV: {
            "Mandera": {"county_code": "009"},
            "Meru": {"deputy_county_governor": "M'Ethingia Mutuma Isaac"},
            "Kitui": {"votes_garnered": "198,004"},
        },
        MP: {
            "044": {"other_names": "Mohamed Abdi"},
            "062": {"votes_garnered": "24,011"},
            "069": {"county_name": "Kitui", "const_name": "Mwingi Central",
                    **mp("Mulyungi", "Gideon Mutemi", *WDM_K, "35,846")},
            "071": {"county_name": "Kitui"},
            "089": {"const_name": "Kinangop",
                    **mp("Kwenya", "Thuku Zachary", "Jubilee Party", "JP", "39,331")},
            "128": mp("Ngikolong", "Nicholas Ngikor Nixon", "Jubilee Party", "JP", "4,868"),
            "157": {"county_name": "Baringo", "const_name": "Tiaty",
                    **mp("Kassait", "William Kamket", "Kenya African National Union",
                         "KANU", "17,933")},
            "200": {"votes_garnered": "17,543"},
            "209": {"votes_garnered": "17,696"},
            "210": {"votes_garnered": "24,738"},
            "225": {"county_name": "Busia", "const_name": "Teso North",
                    **mp("Oku", "Edward Kaunya", *ODM, "23,403")},
            "232": {"surname": "Ochieng"},
            "269": {"votes_garnered": "14,478"},
        },
    },
    # The gazette itself was wrong.
    "corrigenda": {
        MP: {
            "020": {"surname": "Yakub", "other_names": "Adow Kuno"},
            # Printed as 045 (Kisii); Homa Bay is 043. No corrigendum published.
            "245": {"county_code": "043"},
        },
        MCA: {
            "0059": {"votes": "3314"},
            "0319": {"votes": "4844"},
            "0354": {"surname": "Nganga", "other_names": "Alex Mutambu"},
            "0711": {"other_names": "Gilbert Kipchumba"},
            "0730": {"surname": "Yego", "other_names": "Thomas Kiprugut"},
            "1183": {"ward_name": "North Uyoma"},
            "1184": {"ward_name": "South Uyoma"},
            "1185": {"ward_name": "West Uyoma"},
            "1187": {"votes": "6159"},
            "1190": {"other_names": "Kelvin Odhiambo"},
            "1203": {"surname": "Ajumbo", "other_names": "Mildred Achieng Biko"},
            "1239": {"other_names": "David Hamilton"},
            "1250": {"other_names": "David Odhiambo"},
            "1396": {"surname": "Samora", "other_names": "Mwaura Wacira"},
            # Printed with four digits; constituency codes have three.
            **{str(ward): {"constituency_code": "285"} for ward in range(1421, 1426)},
        },
    },
    # Seats not filled on 9 August 2022.
    "postponed": {
        GOV: {
            "Mombasa": governor("Nassir Abdullswamad Sheriff", "Foleni Francis Thoya",
                                *ODM, "119,083"),
            "Kakamega": governor("Barasa Fernandes Odinga", "Ayub Savula Angatia",
                                 *ODM, "192,929"),
        },
        MP: {
            "071": mp("Mboni", "David Mwalika", *WDM_K, "19,745"),
            "131": mp("Titus", "Lotee", *KUP, "20,073"),
            "132": mp("Pkosing", "David Losiakou", *KUP, "28,225"),
            "173": mp("Chebor", "Paul Kibet", *UDA, "27,021"),
        },
        MCA: {
            "0279": mca("Kirima", "Fredrick Mubichi", *UDA, "2026"),
            "1407": mca("Kimondo", "Francis Kiragu", "Independent", "IND", "2098"),
            "0336": mca("Musyimi", "Alphonce Mukwayu", "Wiper Democratic Movement",
                        "WDM", "2365", "Wiper Democratic Movement Party"),
            "0888": mca("Towett", "Samwel Kipkoech", *UDA, "5819"),
            "1021": mca("Muchelule", "Yassin Waluchio", "Kenya African National Union",
                        "KANU", "1525"),
            "1174": mca("Obiero", "Brian Chieng’ Anyango", "Independent", "IND", "3469"),
            "1424": mca("Karani", "Patrick", "Jubilee Party", "JP", "1109"),
        },
    },
}


def write_row(values):
    out = io.StringIO()
    csv.writer(out, lineterminator="").writerow(values)
    return out.getvalue()


def apply(name, fixes, fix_header):
    path = DATA / name
    lines = path.read_bytes().decode("utf-8").splitlines(keepends=True)
    header = [column.strip() for column in next(csv.reader([lines[0]]))]
    key = header.index(KEY[name])
    if fix_header:
        end = lines[0][len(lines[0].rstrip("\r\n")):]
        lines[0] = write_row(header) + end

    seen, changed = set(), 0
    for i, line in enumerate(lines[1:], start=1):
        body = line.rstrip("\r\n")
        row = next(csv.reader([body]))
        fix = fixes.get(row[key])
        if fix is None:
            continue
        seen.add(row[key])
        new = list(row)
        for column, value in fix.items():
            new[header.index(column)] = value
        if new != row:
            lines[i] = write_row(new) + line[len(body):]
            changed += 1
    if missing := set(fixes) - seen:
        sys.exit(f"Error: {name}: rows not found: {sorted(missing)}")

    data = "".join(lines).encode("utf-8")
    path.write_bytes(data)
    meta = path.with_name(name + ".meta.yml")
    digest = hashlib.sha256(data).hexdigest()
    meta.write_text(re.sub(r'(?m)^checksum_sha256: "[0-9a-f]*"',
                           f'checksum_sha256: "{digest}"',
                           meta.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"{name}: {changed} rows changed")


def main():
    groups = sys.argv[1:] or list(FIXES)
    for group in groups:
        if group not in FIXES:
            sys.exit(f"Error: unknown group {group!r}, choose from {list(FIXES)}")
        print(f"[{group}]")
        for name, fixes in FIXES[group].items():
            apply(name, fixes, fix_header=group == "transcription")


if __name__ == "__main__":
    main()
