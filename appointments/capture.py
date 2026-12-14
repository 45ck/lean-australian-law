"""Materialise the eight observed Trove passages without rewriting their OCR.

The two strings per item are exact visible metadata and article excerpts read
from the live Trove page on 2026-12-14. They are not downloaded PDF bytes.
The Gazette image was viewed for each appointed day and Act identity.
"""
from datetime import datetime
import json
import re
from pathlib import Path

from appointments.check import HERE, digest, normal
from starts.run import load
from whole.library import index, read_entry

OBSERVATIONS = [
    ("act-1995-068", "Uncollected Goods Act 1995", "231951944", "1996-03-15", 33, 1083,
     "Fri 15 Mar 1996 [Issue No.33]  Page 1083", [],
     """LEGISLATION
Proclamations
UNCOLLECTED GOODS ACT 1995 No. 68—PROCLAMATION
G. S. SAMUELS, A.C., Governor.
I, the Honourable Gordon Samuels AC, Governor of the State of New
South Wales, with the advice of the Executive Council, and in pursuance
of section 2 of the Uncollected Goods Act 1995, do, by this my
Proclamation, appoint 15 March 1996 as the day on which that Act
commences.
Signed and sealed at Sydney, this 13th day of March 1996.
By His Excellency's Command,
Attorney General.
GOD SAVE THE QUEEN!"""),
    ("act-1996-074", "Hawkesbury Racecourse Act 1996", "231988398", "1999-07-02", 76, 4607,
     "Fri 2 Jul 1999 [Issue No.76]  Page 4607", [],
     """LEGISLATION
Proclamations
Hawkesbury Racecourse Act 1996 No
74—Proclamation
(L.S.) GORDON SAMUELS, Governor.
I, the Honourable Gordon Samuels AC, Governor of the State of New South Wales,
with the advice of the Executive Council, and in pursuance of section 2 of the
Hawkesbury Racecourse Act 1996, do, by this my Proclamation, appoint 2 July
1999 as the day on which that Act commences.
Signed and sealed at Sydney, this 30th day of June 1999.
By His Excellency's Command,
J. RICHARD FACE, M.P.,
Minister for Gaming and Racing.
GOD SAVE THE QUEEN!"""),
    ("act-1993-094", "Choice of Law (Limitation Periods) Act 1993", "231948080", "1993-12-03", 134, 7067,
     "Fri 3 Dec 1993 [Issue No.134]  Page 7067", [],
     """CHOICE OF LAW (LIMITATION PERIODS) ACT 1993
PROCLAMATION
P. R. SINCLAIR, Governor.
I, Rear Admiral PETER ROSS SINCLAIR, A.C., Governor of the State
of New South Wales, with the advice of the Executive Council, and in
pursuance of section 2 of the Choice of Law (Limitation Periods) Act
1993, do, by this my Proclamation, appoint 3 December 1993 as the day
on which that Act commences.
Signed and sealed at Sydney, this 1 day of December 1993.
By His Excellency's Command,
none

Help
/ Attorney General.
GOD SAVE THE QUEEN!"""),
    ("act-1992-080", "Bank Integration Act 1992", "231923114", "1993-02-01", 9, 265,
     "Fri 29 Jan 1993 [Issue No.9]  Page 265", [("section 2 of die Bank", "section 2 of the Bank")],
     """LI (ilSLATION
Proclamations
BANK INTEGRATION ACT 1992 No. 80—PROCLAMATION
(L.S.) P. R. SINCLAIR, Governor.
I, Rear Admiral PETER ROSS SINCLAIR, A.C., Governor of the State
of New South Wales, with the advice of the Executive Council, and in
pursuance of section 2 of die Bank Integration Act 1992, do, by this my
Proclamation, appoint 1 February 1993 as the day on which that Act
commences.
Signed and sealed at Sydney, this 27th day of January, 1993.
By His Excellency's Command,
JOHNFAHEY,
Premier and Treasurer.
GOD SAVE THE QUEEN!"""),
    ("act-1992-104", "Commonwealth Powers (State Banking) Act 1992", "231922499", "1993-01-11", 1, 1,
     "Fri 8 Jan 1993 [Issue No.1]  Page 1", [],
     """LEGISLATION
Proclamations
COMMONWEALTH POWERS (STATE BANKING) ACT 1992 No.
104—PROCLAMATION
none

Help
, Governor.
I, Rear Admiral PETER ROSS SINCLAIR, A.C, Governor of the State
of New South Wales, with the advice of the Executive Council, and in
pursuance of section 2 of the Commonwealth Powers (State Banking) Act
1992, do, by this my Proclamation, appoint 11th January, 1993
as the day on which that Act commences.
Signed and sealed at Sydney, this 23rd day of December, 1992.
By His Excellency's Command,
Minister for Finance and Assistant Treasurer.
GOD SAVE THE QUEEN!"""),
    ("act-1993-109", "Wagga Wagga Racecourse Act 1993", "231948982", "1994-04-22", 65, 2004,
     "Fri 6 May 1994 [Issue No.65]  Page 2004", [("day (Mi which", "day on which")],
     """Proclamations
WAGGA WAGGA RACECOURSE ACT 1993 No. 109—
PROCLAMATION
P. R. SINCLAIR, Governor.
I, Rear Admiral PETER ROSS SINCLAIR, A.C., Governor of the State
of New South Wales, with the advice of the Executive Council, and in
pursuance of section 2 of the Wagga Wagga Racecourse Act 1993, do, by
this my Proclamation, appoint 22 April 1994 as the
day (Mi which that Act commences.
Signed and sealed at Sydney, this 20th day of April
1994.
By His Excellency's Command,
CHRIS DCWNY
Minister for Sport, Recreation and Racing.
GOD SAVE THE QUEEN!"""),
    ("act-1997-056", "Australian Mutual Provident Society (Demutualisation and Reconstruction) Act 1997", "231978029", "1997-08-11", 88, 6087,
     "Fri 8 Aug 1997 [Issue No.88]  Page 6087", [("Demutualisathn", "Demutualisation")],
     """LEGISLATION
Proclamations
AUSTRALIAN MUTUAL PROVIDENT SOCIETY
(DEMUTUALISATION AND RECONSTRUCTION) ACT 1997
No 56—PROCLAMATION
(L.S.) GORDON SAMUELS, Governor.
I, die Honourable Gordon Samuels AC, Governor of the State of New South
Wales, with the advice of the Executive Council, and in pursuance of section
2 of the Australian Mutual Provident Society (Demutualisathn and
Reconstruction) Act 1997, do, by this my Proclamation, appoint 11 August
1997 as the day on which that Act commences.
Signed and sealed at Sydney, this 6th day of August 1997.
Bv His Excellency's Command,
none

Help
Attorney General,
GOD SAVE THE QUEEN!"""),
    ("act-1996-102", "Trans-Tasman Mutual Recognition (New South Wales) Act 1996", "231976530", "1996-12-04", 142, 7863,
     "Wed 4 Dec 1996 [Issue No.142 (SPECIAL SUPPLEMENT)]  Page 7863", [],
     """TRANS-TASMAN MUTUAL RECOGNITION (NEW SOUTH
WALES) ACT 1996 No 102—PROCLAMATION
(L.S.) G. SAMUELS, Governor.
I, the Honourable Gordon Samuels AC, Governor of the State of New South
Wales, with the advice of the Executive Council, and in pursuance of section
2 of the Trans-Tasman Mutual Recognition (New South Wales) Act 1996,
do, by this my Proclamation, appoint 4 December 1996 as the day on which
that Act commences.
Signed and sealed at Sydney, this 4th day of December 1996.
By His Excellency's Command,
BOB CARR,
Premier
GOD SAVE THE QUEEN!"""),
]


def materialise(books=Path("../books")):
    manifest = json.loads((HERE/"receipts.json").read_bytes())
    records = [r for r in manifest["receipts"] if r["retrieval"] != "trove_ocr_with_image_check"]
    _, rows, keys = load()
    entries = {e["id"].split("/")[-1]: e for e in index(books)}
    with (books/"books.dat").open("rb") as stream:
        for ident,title,article,appointed,gazette,page,metadata,edits,excerpt in OBSERVATIONS:
            raw = metadata + "\n\n" + excerpt + "\n"
            text_file = "trove-" + article + ".txt"
            (HERE/"text"/text_file).write_text(raw)
            compact = normal(raw)
            changes = []
            for old, new in edits:
                assert compact.count(old) == 1
                a = compact.index(old)
                changes.append({"span":[a,a+len(old)], "ocr":old, "image_reading":new})
                compact = compact[:a]+new+compact[a+len(old):]
            clause = re.search(r"in pursuance of section 2 .*?that Act commences\.",compact)[0]
            a = compact.index(clause)
            entry = entries[ident]
            i = keys.index(entry["id"])
            body = read_entry(stream, entry)
            ca,cb = rows[i][3:5]
            published = datetime.strptime(metadata.split(" [")[0], "%a %d %b %Y").date().isoformat()
            r = dict(id=ident,title=title,appointed=appointed,published=published,
                gazette=gazette,printed_page=page,article=article,
                url="https://trove.nla.gov.au/newspaper/article/"+article,
                retrieval="trove_ocr_with_image_check",text_file=text_file,
                text_sha256=digest(raw.encode()), text_scope="Exact visible Gazette metadata and article excerpt, joined by one blank line. Site navigation and other articles omitted.",
                metadata=metadata,ocr_edits=changes,clause=clause,clause_span=[a,a+len(clause)],
                clause_sha256=digest(clause.encode()),
                image_observation={"checked_on":"2026-12-14", "checked_by":"AI visual inspection of original Gazette scan in Trove", "fields":["Act title","Act year","section 2","appointed day"], "pdf_bytes_obtained":False,"screenshot_bytes_pinned":False},
                edition=entry["id"],ordinal=i,archive_sha256=digest(body.encode()),
                archive_clause_span=[ca,cb],archive_clause=body[ca:cb],
                notice=f"Gazette {gazette}, {published}, page {page}; NLA Trove article {article}")
            if ident != "act-1993-094":
                r["image_observation"]["fields"].append("Act number")
            else:
                r["identity_crosswalk"]={
                    "url":"https://legislation.nsw.gov.au/view/pdf/asmade/act-1993-94",
                    "retrieval":"official_pdf_web_extraction",
                    "text":"CHOICE OF LAW (LIMITATION PERIODS) ACT 1993 No. 94",
                    "text_sha256":digest(b"CHOICE OF LAW (LIMITATION PERIODS) ACT 1993 No. 94"),
                    "extraction_lines":[0,0],"pdf_page":1,
                    "web_reference":"turn834716779view0",
                    "scope":"Identity only: Gazette title lacks Act number."}
            if published > appointed:
                r["withheld_reason"]="The observed Gazette publication is after the appointed day. Earlier publication or legal treatment must be established before binding."
            records.append(r)
    manifest.update(receipts=records,schema=2)
    (HERE/"receipts.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")


if __name__ == "__main__":
    materialise()
