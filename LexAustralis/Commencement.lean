/- Historical model for the Interpretation Act 1987 (NSW), s 2(4).
   Days are proleptic Gregorian ordinals, starting with 1 on 0001-01-01.
   For all naturals we prove the ordering rule. The source dates are inputs. -/
namespace LexAustralis

inductive Provision where
  | original81 | originalSchedule1 | replacementSchedule1 | other
  deriving DecidableEq, Repr

def later (appointed gazetted : Option Nat) : Option Nat :=
  match appointed, gazetted with
  | some a, some b => some (max a b)
  | _, _ => none

def commencement (p : Provision) (a b : Option Nat) : Option Nat :=
  match p with
  | .original81 | .originalSchedule1 => later a b
  | _ => none

theorem both_required (a b : Option Nat) :
    later a b = none ↔ a = none ∨ b = none := by
  cases a <;> cases b <;> simp [later]

theorem has_started_iff (a b day : Nat) :
    (∃ d, later (some a) (some b) = some d ∧ d ≤ day) ↔ a ≤ day ∧ b ≤ day := by
  simp [later, Nat.max_le]

theorem replacement_excluded (a b : Option Nat) :
    commencement .replacementSchedule1 a b = none := rfl

theorem original_history :
    commencement .original81 (some 725615) (some 725492) = some 725615 ∧
    commencement .originalSchedule1 (some 725615) (some 725492) = some 725615 := by
  decide

theorem federal_later :
    commencement .original81 (some 725492) (some 725615) = some 725615 := by
  decide

end LexAustralis
