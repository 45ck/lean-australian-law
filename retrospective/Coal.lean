/- Retrospective validation under the two Coal Industry statutes.
   Day ordinals and a separate knowledge cut-off prevent look-ahead. -/
namespace Coal
abbrev Evidence := Option Bool
def assent : Nat := 730944
def deemed : Nat := 730850
def dissolution : Nat := 730851

def start (provision : Nat) : Option Nat :=
  match provision with
  | 1 | 2 | 6 => some assent
  | 3 | 4 | 5 => some deemed
  | _ => none

-- The earlier proclamation date is attributed only via the 2002 validation route.
def validate (known atDay : Nat) (identified otherwiseEffective : Evidence) : Option Nat :=
  if known ≥ assent ∧ atDay ≥ deemed ∧ identified = some true ∧ otherwiseEffective = some true
  then some dissolution else none

-- A negative result excludes this route only. An unknown fact cannot confer validity.
def both : Evidence → Evidence → Evidence
  | some false, _ | _, some false => some false
  | some true, some true => some true
  | _, _ => none

def reach (operative past power : Evidence) : Evidence :=
  both (both operative past) power

-- The review occurs after s 6 becomes available. Its effect can reach an earlier
-- event. Keep review time distinct from the event whose validity is considered.
def cthAt (known reviewed eventDay : Nat) (past power : Evidence) : Evidence :=
  reach (some (decide (known ≥ assent ∧ reviewed ≥ assent ∧
    eventDay ≤ known ∧ eventDay ≤ reviewed))) past power

-- Ordinary post-event query: review using evidence available on the known day.
def cth (known eventDay : Nat) (past power : Evidence) : Evidence :=
  cthAt known known eventDay past power

def nsw (clauseApplicable past power : Evidence) : Evidence :=
  reach clauseApplicable past power

-- Only report the counterfactual result inside the validated scope.
def consequence (scope hypothetical : Evidence) : Evidence :=
  if scope = some true then hypothetical else none

theorem before_assent (k d : Nat) (hk : k < assent) (x y : Evidence) :
    validate k d x y = none := by simp [validate, Nat.not_le.mpr hk]

theorem earlier_section (d : Nat) (h : deemed ≤ d) :
    validate assent d (some true) (some true) = some dissolution := by simp [validate,h]

theorem review_before_validation (k r d : Nat) (h : r < assent) (x y : Evidence) :
    cthAt k r d x y = some false := by simp [cthAt,Nat.not_le.mpr h,reach,both]

theorem knowledge_before_validation (k r d : Nat) (h : k < assent) (x y : Evidence) :
    cthAt k r d x y = some false := by simp [cthAt,Nat.not_le.mpr h,reach,both]

theorem earlier_act_reached (d : Nat) (h : d ≤ assent) :
    cth assent d (some true) (some true) = some true := by simp [cth,cthAt,h,reach,both]

theorem future_event_not_observed (k r d : Nat) (h : k < d) (x y : Evidence) :
    cthAt k r d x y = some false := by simp [cthAt,Nat.not_le.mpr h,reach,both]

theorem unsupported_power (a b : Evidence) : reach a b (some false) = some false := by
  unfold reach
  cases both a b with
  | none => rfl
  | some x => cases x <;> rfl

theorem no_cure_for_other_defect (e : Evidence) :
    consequence e (some false) ≠ some true := by simp [consequence]

theorem concurrent_possible :
    cth assent assent (some true) (some true) = some true ∧
    nsw (some true) (some true) (some true) = some true := by decide +revert

theorem no_presumed_state_power :
    nsw (some true) (some true) none = none := rfl

def code : Evidence → String
  | none => "?"
  | some false => "N"
  | some true => "Y"

def inputs : List Evidence := [none, some false, some true]
def dayCode (n : Option Nat) := (n.map toString).getD "?"
end Coal

open Coal
def main : IO Unit := do
  for i in [0:8] do IO.println (dayCode (start i))
  for k in [assent-1,assent,assent+1] do
    for d in [deemed-1,deemed,dissolution,assent-1,assent,assent+1] do
      for a in inputs do
        for b in inputs do IO.println (dayCode (validate k d a b))
      for past in inputs do
        for federalPower in inputs do
          for statePower in inputs do
            for applies in inputs do
              for otherwise in inputs do
                let f := cth k d past federalPower
                let s := nsw applies past statePower
                IO.println (code f ++ code s ++ code (consequence f otherwise) ++ code (consequence s otherwise))
  -- Review and knowledge dates may differ. These cases are separate from the
  -- ordinary queries above so the original knowledge-leak regression remains stable.
  for k in [assent-1,assent,assent+1] do
    for r in [assent-1,assent,assent+1] do
      if r != k then
        for d in [deemed-1,deemed,dissolution,assent-1,assent,assent+1] do
          for past in inputs do
            for federalPower in inputs do
              for statePower in inputs do
                for applies in inputs do
                  for otherwise in inputs do
                    let f := cthAt k r d past federalPower
                    let s := nsw applies past statePower
                    IO.println (code f ++ code s ++ code (consequence f otherwise) ++ code (consequence s otherwise))
