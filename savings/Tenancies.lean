/- NSW Residential Tenancies Amendment Act 2024 No 75, Schedule 1.
   Historical scope questions only. Dates are verified local YYYYMMDD values.
   Callers must establish that the agreement, event and issue are in scope. -/
namespace Tenancies

abbrev Day := Nat
abbrev Fact := Option Bool

-- Both proclaimed dates are appointed days, not dates of signature.
def assent : Day := 20241031
def repeal : Day := 20241213
def substitution : Day := 20250519
def dataStart : Day := 20250701
def cutoff : Day := 20250930

def commencement : Nat → Option Day
  | 5 | 7 | 20 | 21 => some assent
  | 8 | 24 => some repeal
  | 22 => some dataStart
  | 1 | 2 | 3 | 4 | 6 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 23 =>
    some substitution
  | _ => none

theorem total_schedule (item : Nat) (lo : 1 ≤ item) (hi : item ≤ 24) :
    (commencement item).isSome = true := by
  have result : ∀ i : Fin 25, i.val ≠ 0 → (commencement i.val).isSome = true := by decide
  exact result ⟨item, Nat.lt_succ_of_le hi⟩ (Nat.ne_of_gt lo)

theorem different_clocks :
    commencement 7 = some assent ∧ commencement 8 = some repeal ∧
    commencement 24 = some repeal ∧ commencement 12 = some substitution ∧
    assent < repeal ∧ repeal < substitution := by decide

def both : Fact → Fact → Fact
  | some false, _ | _, some false => some false
  | some true, some true => some true
  | _, _ => none

def neg (f : Fact) : Fact := f.map (!·)

def earlier (event : Option Day) (threshold : Day) : Fact :=
  event.map (fun e => decide (e < threshold))

-- Clause 34(4). The contract date is distinct from first occupation.
inductive Term where
  | periodic | underTwoYears | atLeastTwoYears | unresolved

def shortFixed : Term → Fact
  | .underTwoYears => some true
  | .unresolved => none
  | _ => some false

def excluded (entered : Option Day) (term : Term) : Fact :=
  both (shortFixed term) (earlier entered repeal)

theorem boundary (term : Term) : excluded (some repeal) term = some false := by
  cases term <;> rfl

theorem old_short (day : Day) (h : day < repeal) :
    excluded (some day) .underTwoYears = some true := by
  simp [excluded, earlier, shortFixed, h, both]

theorem unknown_contract : excluded none .underTwoYears = none := rfl

-- Each row examines an event no later than the observation date.
-- none at the outer level means the snapshot lies outside this comparison.
abbrev Row := Option (List Fact)

def invalid (asOf start : Day) (event : Option Day) : Bool :=
  asOf < start || cutoff < asOf || event.any (asOf < ·)

-- Clause 34. Result order: amended s 41 route, saved s 42, cl 34(3) separation,
-- then the narrow prohibition under saved s 42(1) during the fixed term.
def rent (asOf : Day) (entered : Option Day) (term : Term)
    (withinTerm specifiesAmountOrMethod : Fact) : Row :=
  if invalid asOf repeal entered then none else
    let x := excluded entered term
    some [neg x, x, x, both x (both withinTerm (neg specifiesAmountOrMethod))]

theorem no_backfill (d : Day) (h : d < repeal) (entry : Option Day) (t : Term) (a b : Fact) :
    rent d entry t a b = none := by simp [rent, invalid, h]

-- Section 41(2). The second agreement is assumed to be subsequent and
-- entered on/after repeal. The first agreement's exclusion takes priority.
structure Pair where
  samePremises : Fact
  renewalOrReplacement : Fact
  sameLandlord : Fact
  commonTenant : Fact
  occupiesImmediatelyBothSides : Fact

def joinUnder41 (firstExcluded : Fact) (p : Pair) : Fact :=
  both (neg firstExcluded) (both p.samePremises (both p.renewalOrReplacement
    (both p.sameLandlord (both p.commonTenant p.occupiesImmediatelyBothSides))))

theorem no_merger (p : Pair) : joinUnder41 (some true) p = some false := rfl

-- Clauses 33 and 35. Query an existing agreement. Consent concerns a
-- landlord's consent in force immediately before Division 8 commenced.
def terms (asOf : Day) (priorConsent : Fact) : Row :=
  if invalid asOf substitution none then none else
    some [some true, some true, priorConsent]

theorem consent_gap : terms substitution none = some [some true, some true, none] := rfl

-- Clause 36. Distinguish whole-Act preservation, s 87 protection and prior s 111.
def notice (asOf : Day) (served : Option Day) (under84to87 : Fact) : Row :=
  if invalid asOf substitution served then none else
    let before := earlier served substitution
    some [both under84to87 before, before, before]

theorem same_day (basis : Fact) :
    notice substitution (some substitution) basis = some [some false, some false, some false] := by
  cases basis with
  | none => rfl
  | some b => cases b <;> rfl

theorem distinct_scopes (d : Day) (h : d < substitution) :
    notice substitution (some d) (some false) = some [some false, some true, some true] := by
  have ok : ¬ cutoff < substitution := by decide
  simp [notice, invalid, earlier, h, Nat.not_lt.mpr (Nat.le_of_lt h), both, ok]

def tag : Fact → String
  | none => "?"
  | some false => "0"
  | some true => "1"

def showRow : Row → String
  | none => "-"
  | some xs => String.join (xs.map tag)

def facts : List Fact := [none, some false, some true]
def days : List Day :=
  [20241030,20241031,20241101,20241212,20241213,20241214,20250402,
   20250518,20250519,20250520,20250630,20250701,20250702,20250930,20251001]

def replay : IO Unit := do
  for item in List.range 26 do IO.println ((commencement item).getD 0)
  for d in days do
    for e in (none :: days.map some) do
      for t in [Term.periodic,.underTwoYears,.atLeastTwoYears,.unresolved] do
        for a in facts do
          for b in facts do IO.println (showRow (rent d e t a b))
      for basis in facts do IO.println (showRow (notice d e basis))
    for prior in facts do IO.println (showRow (terms d prior))
  for x in facts do
    for p in facts do
      for r in facts do
        for l in facts do
          for t in facts do
            for o in facts do IO.println (tag (joinUnder41 x ⟨p,r,l,t,o⟩))

end Tenancies

def main : IO Unit := Tenancies.replay
