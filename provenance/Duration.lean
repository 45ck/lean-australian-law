/- Conditional duration of a single NSW s 8 proclamation in civil days.
   Later instruments and legal validity are external questions. -/
namespace Proclamation

inductive Reading where
  | inclusive | exclusive | unsettled
  deriving DecidableEq

def lastDay (start days : Nat) : Reading → Nat
  | .inclusive => start + days - 1
  | .exclusive | .unsettled => start + days

-- The result concerns only the original text, conditional on its validity.
-- Revocation is a fact as of the query. Missing evidence stays unknown.
def within (start days query : Nat) (rule : Reading) (revoked : Option Bool) : Option Bool :=
  if days = 0 ∨ days > 30 then none
  else if query < start ∨ query > lastDay start days rule ∨ revoked = some true then some false
  else if rule = .unsettled ∧ query = start + days then none
  else revoked.map Bool.not

theorem past_cap (s d q : Nat) (rule : Reading) (r : Option Bool)
    (term : 0 < d ∧ d ≤ 30) (late : s + 30 < q) :
    within s d q rule r = some false := by
  have gone : q > lastDay s d rule := by cases rule <;> simp [lastDay] <;> omega
  simp [within, gone, show d ≠ 0 by omega, term.2]

theorem revoked_closes (s q : Nat) (rule : Reading) :
    within s 30 q rule (some true) = some false := by simp [within]

theorem no_positive_without_evidence (s d q : Nat) (rule : Reading) :
    within s d q rule none ≠ some true := by
  simp only [within]
  split <;> simp_all

theorem boundary (s : Nat) :
    within s 30 (s + 30) .unsettled (some false) = none := by
  simp [within, lastDay]

theorem overlong (s d q : Nat) (rule : Reading) (r : Option Bool) (h : d > 30) :
    within s d q rule r = none := by simp [within, h]

end Proclamation
open Proclamation
#print axioms Proclamation.past_cap
#print axioms Proclamation.revoked_closes
#print axioms Proclamation.no_positive_without_evidence
#print axioms Proclamation.boundary
#print axioms Proclamation.overlong

def code : Option Bool → String
  | some true => "Y"
  | some false => "N"
  | none => "?"

def main (args : List String) : IO Unit := do
  let [published, collected] := args | throw (IO.userError "publication and collection days")
  let some s := published.toNat? | throw (IO.userError "publication")
  let some c := collected.toNat? | throw (IO.userError "collection")
  for d in [:32] do
    for q in (List.range 34).map (· + s - 1) ++ [c] do
      for rule in [Reading.inclusive, .exclusive, .unsettled] do
        for revocation in [none, some false, some true] do
          IO.println s!"{d}\t{q}\t{code (within s d q rule revocation)}"
