namespace LexAustralis.Transitions

inductive Area where
  | cth | nsw
  deriving Repr, DecidableEq

inductive Subject where
  | revival | earlierOperation | accrued | penalty | proceedings
  | proofOfPastAct | savedInterest | amendmentOrValidation | earlierSaving
  deriving Repr, DecidableEq

inductive Result where
  | unknown | outside | specific | preserved | noRevival
  | continues | replacement | temporallyCovered | oldEmployerExcluded
  deriving Repr, DecidableEq

abbrev Fact := Option Bool

-- A negative scope or qualification does not determine the opposite legal outcome.
def gated (scope contrary qualified : Fact) (value : Result) : Result :=
  match scope, contrary, qualified with
  | some false, _, _ => .outside
  | none, _, _ => .unknown
  | _, some true, _ => .specific
  | _, none, _ => .unknown
  | _, _, none => .unknown
  | _, _, some false => .outside
  | _, _, some true => value

def effect (a : Area) (s : Subject) : Result :=
  match s with
  | .revival => .noRevival
  | .earlierOperation | .accrued | .penalty | .proceedings => .preserved
  | _ => match a with
    | .nsw => .preserved
    | .cth => .outside

def savings (a : Area) (s : Subject) (scope contrary qualified : Fact) : Result :=
  gated scope contrary qualified (effect a s)

theorem no_assumed_saving (a : Area) (s : Subject) :
    savings a s (some true) (some false) none = .unknown := rfl

theorem specific_first (a : Area) (s : Subject) (q : Fact) :
    savings a s (some true) (some true) q = .specific := rfl

theorem no_general_revival (a : Area) :
    savings a .revival (some true) (some false) (some true) = .noRevival := rfl

theorem prior_saving (q : Fact) :
    savings .nsw .earlierSaving (some true) (some false) q =
    gated (some true) (some false) q .preserved := rfl

-- NSW s 29, only if the repealing instrument actually substitutes new provisions.
def substitution (day repeal start : Nat) (linked contrary : Fact) : Result :=
  if day < repeal then .outside else
  gated linked contrary (some true) (if day < start then .continues else .replacement)

theorem survives_gap (d r s : Nat) (lo : r ≤ d) (hi : d < s) :
    substitution d r s (some true) (some false) = .continues := by
  simp [substitution, Nat.not_lt.mpr lo, hi, gated]

theorem gap_ends (r s : Nat) (ok : r ≤ s) :
    substitution s r s (some true) (some false) = .replacement := by
  simp [substitution, Nat.not_lt.mpr ok, gated]

-- Historical temporal scope in Worthing [7]. No decision about liability or inconsistency.
def partTwo (injury start : Nat) (otherScheduleRule priorEmployer : Fact) : Result :=
  gated (some true) otherScheduleRule (some true)
    (if injury < start then
      match priorEmployer with
      | none => .unknown
      | some false => .oldEmployerExcluded
      | some true => .temporallyCovered
     else .temporallyCovered)

theorem prior_definition_matters (d start : Nat) (early : d < start) :
    partTwo d start (some false) (some false) = .oldEmployerExcluded := by
  simp [partTwo, early, gated]

theorem later_definition_irrelevant (d start : Nat) (later : start ≤ d) (p : Fact) :
    partTwo d start (some false) p = .temporallyCovered := by
  simp [partTwo, Nat.not_lt.mpr later, gated]

-- Partial amendment transactions over stable slots. A failed precondition rejects the whole batch.
structure Patch where
  slot : Nat
  before : Option String
  after : Option String
  deriving Repr

abbrev Edition := Nat → Option String

def edit (e : Edition) (p : Patch) : Option Edition :=
  if e p.slot = p.before then some (fun k => if k = p.slot then p.after else e k) else none

def batch (e : Edition) : List Patch → Option Edition
  | [] => some e
  | p :: ps => (edit e p).bind (fun e' => batch e' ps)

theorem wrong_edition (e : Edition) (p : Patch) (ps : List Patch) (h : e p.slot ≠ p.before) :
    batch e (p :: ps) = none := by simp [batch, edit, h]

theorem apply_exact (e : Edition) (p : Patch) (h : e p.slot = p.before) :
    (edit e p).map (fun d => d p.slot) = some p.after := by simp [edit, h]

theorem untouched {e out : Edition} {key : Nat} {ps : List Patch}
    (away : ∀ p ∈ ps, key ≠ p.slot) (h : batch e ps = some out) :
    out key = e key := by
  induction ps generalizing e with
  | nil => simp [batch] at h; subst out; rfl
  | cons p ps ih =>
    by_cases ok : e p.slot = p.before
    · simp [batch, edit, ok] at h
      rw [ih (fun t ht => away t (by simp [ht])) h]
      simp [away p (by simp)]
    · simp [batch, edit, ok] at h

end LexAustralis.Transitions
