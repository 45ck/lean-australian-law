/- NSW Admission Board Rules 2015. Observation at 30 June 2026, pp 20–21.
   The predicates below address individual conditions, never admission to practice. -/
namespace LexAustralis.Admission

abbrev Fact := Option Bool

def both : Fact → Fact → Fact
  | some false, _ | _, some false => some false
  | some true, some true => some true
  | _, _ => none

def either : Fact → Fact → Fact
  | some true, _ | _, some true => some true
  | some false, some false => some false
  | _, _ => none

inductive Actor where
  | board | legalQualifications | examinations | academicExemptions | practicalTrainingExemptions
  | accreditation | curriculum | quality | executiveOfficer | other

-- 113A. The second field identifies the qualified duty, never its satisfaction.
def continuity (a : Actor) (heldUnder2005 : Fact) : Fact × Fact :=
  match a with
  | .board => (some false, some true)
  | .other => (some false, some false)
  | _ => (heldUnder2005, heldUnder2005)

theorem continuity_needs_basis (a : Actor) (f : Fact)
    (h : (continuity a f).1 = some true) : f = some true := by
  cases a <;> simp_all [continuity]

inductive Regime where
  | newExamination | admission1989 | practitioners1994 | profession2005 | other

-- 114(1). The right to a corresponding credit and the identity of that subject are separate.
def correspondence (r : Regime) (student passed : Fact) : Fact :=
  match r with
  | .other => some false
  | _ => both student passed

-- 114(2). Use an externally validated calendar date in YYYYMMDD format.
def preliminary (student passed credited : Fact) (day : Option Nat) : Fact :=
  both (both student (either passed credited)) (day.map (fun d => decide (d < 19930501)))

theorem cutoff (s p c : Fact) (day : Nat) (late : 19930501 ≤ day) :
    preliminary s p c (some day) = some false := by
  simp only [preliminary, Option.map, Nat.not_lt.mpr late, decide_false]
  generalize both s (either p c) = x
  cases x with
  | none => rfl
  | some t => cases t <;> rfl

theorem credit_suffices (p : Fact) (d : Nat) (early : d < 19930501) :
    preliminary (some true) p (some true) (some d) = some true := by
  cases p with
  | none => simp [preliminary, early, either, both]
  | some x => cases x <;> simp [preliminary, early, either, both]

inductive Award where
  | legalInstitutionsAndOneUnspecified53b

def award (qualified : Fact) : Option Award :=
  if qualified == some true then some .legalInstitutionsAndOneUnspecified53b else none

-- 115. An application and any later exercise of discretion are different questions.
inductive Decision where
  | pending | declined | unconditional | conditional
  deriving DecidableEq

def relief (considersSpecialPrejudice applicationUnderRule : Fact)
    (recorded : Option Decision) : Fact × Option Decision :=
  (considersSpecialPrejudice, if applicationUnderRule == some true then recorded else none)

theorem no_automatic_relief (s a : Fact) : (relief s a none).2 = none := by
  simp [relief]

-- 116(1) and (2). Information includes all required declarations. No fee required
-- is kept distinct from payment and suitable arrangements with the Executive Officer.
def publicationDuty (prescribedForm : Fact) : Fact := prescribedForm

def onlineForm (provided followed info noFee paid arranged : Fact) : Fact :=
  both (both provided followed) (both info (either noFee (either paid arranged)))

-- 116(3). Clearing this obstacle does not prove the application is complete.
def originalBarrier (required supplied : Fact) : Fact :=
  both required (supplied.map (!·))

theorem outstanding_original (a b c d e f : Fact) :
    onlineForm a b c d e f = some true →
    originalBarrier (some true) (some false) = some true := by
  intro _
  rfl

theorem arrangement_insufficient (a b d e : Fact) :
    onlineForm a b (some false) d e (some true) = some false := by
  unfold onlineForm
  generalize both a b = x
  cases x with
  | none => rfl
  | some t => cases t <;> rfl

end LexAustralis.Admission
