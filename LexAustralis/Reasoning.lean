/- A small evidence algebra. The two bits store support and opposition independently.
   The compiler target is a stack machine with explicit failure on underflow. -/
namespace LexAustralis.Reasoning

structure Evidence where
  pos : Bool
  neg : Bool
  deriving Repr, DecidableEq

def flip (x : Evidence) : Evidence := ⟨x.neg, x.pos⟩
def both (x y : Evidence) : Evidence := ⟨x.pos && y.pos, x.neg || y.neg⟩
def either (x y : Evidence) : Evidence := ⟨x.pos || y.pos, x.neg && y.neg⟩
def collect (x y : Evidence) : Evidence := ⟨x.pos || y.pos, x.neg || y.neg⟩

inductive Term where
  | atom (key : Nat)
  | opposite (a : Term)
  | joint (a b : Term)
  | alternative (a b : Term)
  | sources (a b : Term)
  deriving Repr

abbrev Facts := Nat → Evidence

def eval (f : Facts) : Term → Evidence
  | .atom k => f k
  | .opposite x => flip (eval f x)
  | .joint x y => both (eval f x) (eval f y)
  | .alternative x y => either (eval f x) (eval f y)
  | .sources x y => collect (eval f x) (eval f y)

inductive Op where
  | load (key : Nat)
  | reversePolarity | meet | join | accumulate

def emit : Term → List Op → List Op
  | .atom n, k => .load n :: k
  | .opposite a, k => emit a (.reversePolarity :: k)
  | .joint a b, k => emit a (emit b (.meet :: k))
  | .alternative a b, k => emit a (emit b (.join :: k))
  | .sources a b, k => emit a (emit b (.accumulate :: k))

abbrev Stack := List Evidence

def execute (f : Facts) : List Op → Stack → Option Stack
  | [], s => some s
  | .load i :: k, s => execute f k (f i :: s)
  | .reversePolarity :: k, x :: s => execute f k (flip x :: s)
  | .meet :: k, y :: x :: s => execute f k (both x y :: s)
  | .join :: k, y :: x :: s => execute f k (either x y :: s)
  | .accumulate :: k, y :: x :: s => execute f k (collect x y :: s)
  | _, _ => none

theorem continuation (f : Facts) (t : Term) (k : List Op) (s : Stack) :
    execute f (emit t k) s = execute f k (eval f t :: s) := by
  induction t generalizing k s with
  | atom i => rfl
  | opposite a ih => simp only [emit, ih, execute, eval]
  | joint a b ha hb => simp only [emit, ha, hb, execute, eval]
  | alternative a b ha hb => simp only [emit, ha, hb, execute, eval]
  | sources a b ha hb => simp only [emit, ha, hb, execute, eval]

theorem compiler_correct (f : Facts) (t : Term) :
    execute f (emit t []) [] = some [eval f t] := by
  rw [continuation]
  rfl

theorem double_negative (x : Evidence) : flip (flip x) = x := rfl

theorem disagreement_visible :
    collect ⟨true, false⟩ ⟨false, true⟩ = ⟨true, true⟩ := rfl

theorem missing_exception_cannot_support (x : Evidence) :
    (both x (flip ⟨false, false⟩)).pos = false := by
  simp [both, flip]

-- Provenance of evidence. Any syntactically absent input can vary independently.
def usesKey (i : Nat) : Term → Bool
  | .atom k => i == k
  | .opposite a => usesKey i a
  | .joint a b | .alternative a b | .sources a b => usesKey i a || usesKey i b

theorem irrelevant (i : Nat) (t : Term) (f g : Facts)
    (agree : ∀ j, i ≠ j → f j = g j) (unused : usesKey i t = false) :
    eval f t = eval g t := by
  induction t with
  | atom j =>
    exact agree j (by intro h; subst j; simp [usesKey] at unused)
  | opposite x ih => exact congrArg flip (ih unused)
  | joint a b ha hb =>
    simp [usesKey] at unused
    simp only [eval, ha unused.1, hb unused.2]
  | alternative a b ha hb =>
    simp [usesKey] at unused
    simp only [eval, ha unused.1, hb unused.2]
  | sources a b ha hb =>
    simp [usesKey] at unused
    simp only [eval, ha unused.1, hb unused.2]

end LexAustralis.Reasoning

namespace LexAustralis.Reasoning

-- A narrow issue-routing model. The court's legal characterisations are inputs.
def conflict : Term :=
  .joint (.atom 0) (.alternative (.atom 1) (.joint (.atom 2) (.atom 3)))

def verdict (live result : Evidence) : String :=
  match live, result with
  | ⟨false, true⟩, _ => "not_reached"
  | ⟨false, false⟩, _ => "unknown"
  | ⟨true, true⟩, _ => "contested"
  | _, ⟨true, false⟩ => "inconsistent"
  | _, ⟨false, true⟩ => "not_established"
  | _, ⟨false, false⟩ => "unknown"
  | _, ⟨true, true⟩ => "contested"

theorem route_requires_applicability (f : Facts)
    (h : (f 0).pos = false) : (eval f conflict).pos = false := by
  simp [conflict, eval, both, h]

theorem nondecision (f : Facts) :
    verdict ⟨false, true⟩ (eval f conflict) = "not_reached" := rfl

theorem routes (f : Facts) :
    (eval f conflict).pos = true ↔
      (f 0).pos = true ∧ ((f 1).pos = true ∨
        ((f 2).pos = true ∧ (f 3).pos = true)) := by
  simp [conflict, eval, either, both]

end LexAustralis.Reasoning
