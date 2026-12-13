"""Rebuild specified NSW Board edits. Never use a later snapshot to supply patch text."""
from .data import NOTICES, MARKER, hash_text, norm, need
import re


def once(s, old, new):
    need(bool(old) and old != new and s.count(old)==1, f"ambiguous or stale target {old[:24]}")
    return s.replace(old,new,1)


def span(text, left, right=""):
    need(text.count(left)==1,f"ambiguous start {left}")
    tail = text.split(left,1)[1]
    if right:
        need(tail.count(right)==1,f"ambiguous end {right}")
        tail = tail.split(right,1)[0]
    return tail.strip()


def parts(docs):
    return {k:norm(MARKER.sub("",docs[k])) for k in (*NOTICES,24,25,26)}


def july(old,t):
    def text(k):
        return old[k][1]
    out = {}
    # June and October 2024 onward
    out["60"] = text("60")+" "+span(t[27],"Insert after subrule 60 (3):")
    out["98"] = once(once(text("98"),"grant exemptions","grant an exemption"), " or request","")
    act = t[29].split("Omit the rule. Insert instead:")
    need(len(act)==4,"Ninth Amendment substitutions")
    r29 = act[1].split("(2) Rule 67")[0].strip()
    r67 = act[2].split("(3) Rule 71")[0].strip()
    out["71"] = act[3].split("(4) Rule 80")[0].strip()
    r80 = once(text("80"),"80 (1)","80 "+span(t[29],"adding the heading “","” next to")+" (1)")
    old80 = span(r80," (2) No person", " (3) Subject")
    r80 = once(r80,"(2) No person "+old80,span(t[29],"Omit sub-rule 80 (2). Insert instead:"))
    # December 2024 amendments corrected by January 2025 notice.
    corrected = span(t[30],"should have read as follows:", "2. In rule")
    r29 = once(r29,"(1) "+span(r29," (1) "," (a) has passed"),corrected)
    r67 = once(r67,"things fit","thinks fit")
    # First Amendment 2025. Select the headings and replacement terms from the instructions.
    act = t[32]
    for k in ("7","8","9","53","89","90"):
        header = span(act,f"heading to Rule {k}: “").split("”")[0]
        out[k] = once(text(k), k+" "+text(k)[len(k)+1:][:25], k+" "+header+" "+text(k)[len(k)+1:][:25])
    for k in ("7","9","89","90"):
        need(out[k].count("President") == (2 if k=="90" else 1),"office occurrences")
        out[k] = out[k].replace("President","Presiding Member")
    out["8"] = once(out["8"],"Public Finance and","Government Sector")
    subjects = out["53"]
    for a,b in re.findall(r"In Rule 53, replace “([^”]+)” with “([^”]+)”",act):
        subjects = once(subjects,a,b)
    out["53"] = once(subjects,"Contracts Torts Criminal Law and Procedure",
                     "Criminal Law and Procedure Torts Contracts")+" "+span(act,"In Rule 53, add “").split("”")[0]
    out["67"] = once(r67,"or 66A","or rule 66A")
    out["110–112"] = text("110–112")+" (Repealed)"
    out["113A"] = once(text("113A"),"2005, (2) The Board","2005. (2) The Board")
    # Second Amendment. Use subrule 5's plural target per the June correction.
    out["80"] = once(r80,"exempted,","exempted or credited with,")
    need("replaced with the word ‘exemptions’" in t[34],"plural erratum")
    quoted = re.findall("“([^”]+)”",t[33].split("3 Amendment of NSW Admission Board Rules")[-1])
    insert3,insert5 = [q for q in quoted if q.startswith(("(3A)","(5A)"))]
    r97 = once(text("97"),"97 (1)","97 "+quoted[2]+" (1)")
    for a,b in [("for exemption from some","for a credit towards, or an exemption from some"),
                ("(4) Where a person",insert3+" (4) Where a person"),
                ("may exempt that person","may give credit for or exempt that person"),
                ("grant exemptions to a person pursuant to sub-rule (4) upon",
                 "grant credits or exemptions to a person pursuant to sub-rule (4) upon"),
                ("(6) The Academic",insert5+" (6) The Academic"),
                ("any exemption arising","any credit or exemption arising"),
                ("application for exemption under","application under")]:
        r97=once(r97,a,b)
    out["97"] = r97
    out["29"] = once(r29," Note:", " "+span(t[36],"following new subrule:")+" Note:")
    out["23B"] = span(t[37],"Insert after Rule 23A the following:")
    out["23"] = once(text("23"),"23 The", "23 "+span(t[37],"heading “","” next to")+" The")
    out["4"] = once(once(text("4"),"4 In these","4 Definitions In these"),"Uniform Law means",
                    span(t[35],"definition of “Legal Qualifications Committee”","(2) Third Schedule")+" Uniform Law means")
    return out


def january(old,t):
    out = {}
    r4 = once(old["4"][1],span(t[1],"Remove the following definition:","(2) Move")+" ","")
    pre,rest = r4.split(" Uniform Law means ")
    uniform,rest = rest.rsplit(" Rules means ",1)
    rules,rest = rest.split(" prescribed fee means ")
    offices,student = rest.split(" student-at-law means ")
    out["4"] = f"{pre} prescribed fee means {offices} Rules means {rules} student-at-law means {student} Uniform Law means {uniform}"
    out["116"] = span(t[2],"replace with the following:")
    out["67"] = span(t[3],"Omit the rule. Insert instead:")
    for k,a,b in [("22","Rule 22 Omit the rule. Insert instead:","(2) Rule 23"),
                  ("23","Rule 23 Omit the rule. Insert instead:","(3) Rule 97")]:
        out[k] = span(t[4],a,b)
    r27 = once(old["27A"][1],"the Director of","two persons nominated by")
    heading = span(t[7],"Add the heading “","” after 27A")
    new = span(t[7],"After sub-rule (2) add:","4 Cessation")
    r27 = once(r27,"27A (1)","27A "+heading+" (1)")
    out["27A"] = once(r27," (3) The person"," "+new+" (3) The person")
    r97 = old["97"][1]
    r97 = once(r97,"under this rule to the Legal Qualifications Committee","under this rule")
    subject = "Academic Exemptions Sub-Committee may"
    need(r97.count(subject)==3,"committee insertions")
    r97 = r97.replace(subject,subject[:-3]+"or the Performance Review Sub-Committee may")
    before,rest = r97.split(" (7) Notwithstanding")
    seventh,ninth = rest.split(" (8) An application")
    need(seventh.count("Legal Qualifications")==2, "committee substitutions")
    seventh = seventh.replace("Legal Qualifications","Examinations")
    add = span(t[6],"Insert the following sub-rule:","(8) Rule 97(9)")
    eighth = span(t[4],"Omit the subrule. Insert instead:")
    late = "(9) A person "+span(ninth,"(9) A person")
    late = once(late,"Executive Officer or","Executive Officer, the Performance Review Sub-Committee or")
    late = once(late,"as the Legal Qualifications","as the Examinations Committee or the Legal Qualifications")
    out["97"] = before+" (7) Notwithstanding"+seventh+" "+add+" "+eighth+" "+late
    return out


def amount_list(s):
    return re.findall(r"\$\d[\d,]*(?:/\d+)?",s)


def october(t):
    schedule = span(t[11], "Omit the Schedule. Insert instead:")
    corrected = schedule
    fixes = re.findall("The fee for “([^”]+)” should have been (\\$[0-9,]+)",t[12])
    need(len(fixes)==2, "missing amount correction")
    edits = []
    for label,amount in fixes:
        pattern = " ".join(re.escape(word) for word in label.split()).replace(" ", r"(?: \$[0-9,]+)? ")
        match = re.findall(pattern,corrected)
        need(len(match)==1,"ambiguous late item")
        old, = amount_list(match[0])
        corrected = once(corrected,match[0],once(match[0],old,amount))
        edits.append([hash_text(label),old,amount])
    remove = span(t[12],"The fee item “","” and the accompanying fee")
    removed = re.findall(re.escape(remove)+r" (\$[0-9,]+) ",corrected)
    need(len(removed)==1,"ambiguous removal")
    corrected = once(corrected,remove+" "+removed[0]+" ","")
    need(len(amount_list(corrected))==len(amount_list(schedule))-1, "unexpected row count")
    return dict(before=hash_text(schedule),after=hash_text(corrected),edits=edits,
                removed=[hash_text(remove),removed[0]],remaining_amounts=len(amount_list(corrected)))
