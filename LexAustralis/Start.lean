/- Conditional commencement of a named portion. Day 1 = Gregorian 0001-01-01.
   These are research readings of date expressions. They do not establish legal force. -/
namespace LexAustralis.Start

inductive Trigger where
  | assent | registration | publication | making | appointment
  deriving BEq, DecidableEq, Repr

inductive Rule where
  | fixed (day : Nat) (publicationDuty : Bool)
  | relative (trigger : Trigger) (delay : Nat)
  | byPortion
  | unrecognised
  deriving Repr

structure Fact where
  edition : Nat
  event : Trigger
  day : Nat
  portion : Option Nat := none

def unique (days : List Nat) : Option Nat :=
  match days with
  | [] => none
  | d :: ds => if ds.all (· == d) then some d else none

def matching (id : Nat) (t : Trigger) (part : Option Nat) (facts : List Fact) : List Nat :=
  (facts.filter fun f => f.edition == id && f.event == t && f.portion == part).map Fact.day

def evaluate (id : Nat) (portion : Option Nat) (facts : List Fact) : Rule → Option Nat
  | .unrecognised => none
  | .fixed d _ => some d
  | .relative t delay => (unique (matching id t none facts)).map (· + delay)
  | .byPortion => portion.bind fun p => unique (matching id .appointment (some p) facts)

theorem missing_relative (id : Nat) (p : Option Nat) (t : Trigger) (delay : Nat) :
    evaluate id p [] (.relative t delay) = none := rfl

theorem no_global_appointment (id : Nat) (facts : List Fact) :
    evaluate id none facts .byPortion = none := rfl

theorem wrong_edition (id : Nat) (p : Option Nat) (facts : List Fact) (r : Rule)
    (f : Fact) (h : f.edition ≠ id) :
    evaluate id p (f :: facts) r = evaluate id p facts r := by
  cases r <;> simp [evaluate, matching, h]

theorem conflicting (d e : Nat) (xs : List Nat) (h : d ≠ e) :
    unique (d :: e :: xs) = none := by simp [unique, Ne.symm h]

theorem complete_evidence (d : Nat) (days : List Nat) :
    unique days = some d ↔ days ≠ [] ∧ ∀ x ∈ days, x = d := by
  cases days with
  | nil => simp [unique]
  | cons y ys =>
    by_cases h : y = d
    · subst y
      simp [unique]
    · simp [unique, h]

-- Separate path for a verified absence of an express clause. A parser gap is insufficient.
inductive DefaultContext where
  | commonwealthAct (constitutionalAmendment : Option Bool)
  | nswAct (appointmentSearchComplete : Bool) (appointment : Option (Nat × Nat))
  | commonwealthInstrument

def fallback (applicable noExpressRule : Option Bool) (base : Nat) (ctx : DefaultContext) :
    Option Nat := do
  guard (applicable == some true && noExpressRule == some true)
  match ctx with
  | .commonwealthAct constitutional =>
    return if (← constitutional) then base else base + 28
  | .commonwealthInstrument => return base + 1
  | .nswAct complete appointment =>
    guard complete
    match appointment with
    | none => return base + 28
    | some (d, published) =>
      guard (base ≤ d ∧ d ≤ base + 28)
      return min (max d published) (base+28)

theorem silence_is_not_evidence (applies : Option Bool) (d : Nat) (ctx : DefaultContext) :
    fallback applies none d ctx = none := by simp [fallback, guard, failure, Alternative.failure]

-- Interpretation Act 1987 (NSW), s 23(5)(a). An express power has no s 23(2) cap.
def expressNSW (otherwiseValid : Option Bool) (appointed published : Option Nat) : Option Nat := do
  guard (otherwiseValid == some true)
  return max (← appointed) (← published)

theorem express_late (d p : Nat) (h : d < p) :
    expressNSW (some true) (some d) (some p) = some p := by
  change some (max d p) = some p
  congr 1
  omega

theorem missing_publication (ok : Option Bool) (d : Option Nat) :
    expressNSW ok d none = none := by
  cases ok <;> cases d <;> simp [expressNSW, guard, failure, Alternative.failure]

theorem default_appointment (a d p : Nat) (h : a ≤ d ∧ d ≤ a+28) :
    fallback (some true) (some true) a (.nswAct true (some (d,p))) =
      some (min (max d p) (a+28)) := by
  simp [fallback, guard, h]

theorem publication_bound (a d p : Nat) (h : a ≤ d ∧ d ≤ a+28) (late : a+28 ≤ p) :
    fallback (some true) (some true) a (.nswAct true (some (d,p))) = some (a+28) := by
  rw [default_appointment a d p h]
  congr 1
  omega

theorem default_invalid (a d p : Nat) (h : d < a ∨ a+28 < d) :
    fallback (some true) (some true) a (.nswAct true (some (d,p))) = none := by
  have z : ¬ (a ≤ d ∧ d ≤ a + 28) := by omega
  simp [fallback, guard, z, failure, Alternative.failure]

theorem ordinary_act (d : Nat) :
    fallback (some true) (some true) d (.commonwealthAct (some false)) = some (d+28) := rfl

theorem nsw_incomplete (d : Nat) (p : Option (Nat × Nat)) :
    fallback (some true) (some true) d (.nswAct false p) = none := by simp [fallback, guard, failure, Alternative.failure]

end LexAustralis.Start
