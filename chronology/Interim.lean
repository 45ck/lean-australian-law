/- Conditional reading of NSWGG-2026-11-4, rules 4–6. Each input is evidence
   as at one observation date. Distinct temporal conditions remain separate. -/
namespace BoardInterim
abbrev Fact := Option Bool

def eitherFalse : Fact → Fact → Fact
  | some false, _ | _, some false => some false
  | some true, some true => some true
  | _, _ => none

def during (commenced ended : Fact) : Fact :=
  eitherFalse commenced (ended.map (!·))

structure Snapshot where
  commenced : Fact
  committeePair : Fact
  receipt : Fact
  validChairNominee : Fact
  boardPair : Fact
  validPresidingNominees : Fact
  boardAppointments : Fact

def consequences (s : Snapshot) : List Fact :=
  [s.commenced,
   during s.commenced s.committeePair,
   during s.commenced s.receipt,
   eitherFalse (during s.commenced s.receipt) s.validChairNominee,
   during s.commenced s.boardPair,
   eitherFalse (during s.commenced s.boardAppointments) s.validPresidingNominees]

theorem closed_before (e : Fact) : during (some false) e = some false := rfl

theorem no_inferred_end : during (some true) none = none := rfl

theorem no_implicit_appointment (s : Snapshot) :
    (consequences {s with validPresidingNominees := none, boardAppointments := some false,
                          commenced := some true})[5]? = some none := rfl

theorem nomination_is_distinct (s : Snapshot) :
    (consequences {s with commenced := some true, boardPair := some true,
                          validPresidingNominees := some true, boardAppointments := some false})[4]? =
         some (some false) ∧
    (consequences {s with commenced := some true, boardPair := some true,
                          validPresidingNominees := some true, boardAppointments := some false})[5]? =
         some (some true) := ⟨rfl,rfl⟩

theorem separate_receipt (s : Snapshot) :
    (consequences {s with commenced := some true, committeePair := some true,
                          receipt := none})[2]? = some none := rfl

def tag : Fact → String
  | none => "?"
  | some false => "0"
  | some true => "1"

def inputs : List Fact := [none,some false,some true]
end BoardInterim

open BoardInterim

def main : IO Unit := do
  for a in inputs do
    for b in inputs do
      for c in inputs do
        for d in inputs do
          for e in inputs do
            for f in inputs do
              for g in inputs do
                IO.println (String.join ((consequences ⟨a,b,c,d,e,f,g⟩).map tag))
