namespace LexAustralis.TextEdit

/-- Normalised s 15AA operations. The only supported omission is a final (2). -/
inductive Change where
  | insert | omitLast | substitute

def applyTo (base : String) (action : Change) (arg : String) : Option String :=
  match action with
  | .insert => if base.isEmpty && arg.startsWith "15AA " then some arg else none
  | .substitute =>
    if base.startsWith "15AA " && arg.startsWith "15AA " then some arg else none
  | .omitLast => do
    guard (base.startsWith "15AA " && arg == "(2)")
    let [left, right] := base.splitOn " (2) " | none
    guard (left.contains " (1) " && !right.isEmpty && !base.contains " (3) ")
    return left

structure Step where
  before : String
  op : Change
  argument : String
  after : String

def advance (current : String) (s : Step) : Option String :=
  if current = s.before ∧ applyTo current s.op s.argument = some s.after then
    some s.after
  else none

def reconstruct (current : String) : List Step → Option String
  | [] => some current
  | s :: ss => (advance current s).bind (fun next => reconstruct next ss)

theorem adjacent {text next : String} {s : Step} (h : advance text s = some next) :
    text = s.before ∧ next = s.after ∧ applyTo text s.op s.argument = some next := by
  unfold advance at h
  split at h
  · rename_i ok
    obtain rfl := Option.some.inj h
    exact ⟨ok.1, rfl, ok.2⟩
  · contradiction

theorem reject_gap (text : String) (s : Step) (ss : List Step) (h : text ≠ s.before) :
    reconstruct text (s :: ss) = none := by simp [reconstruct, advance, h]

theorem reject_bad_result (s : Step) (ss : List Step)
    (h : applyTo s.before s.op s.argument ≠ some s.after) :
    reconstruct s.before (s :: ss) = none := by simp [reconstruct, advance, h]

theorem compose (x : String) (a b : List Step) :
    reconstruct x (a ++ b) = (reconstruct x a).bind (fun y => reconstruct y b) := by
  induction a generalizing x with
  | nil => rfl
  | cons s ss ih =>
    cases h : advance x s with
    | none => simp [reconstruct, h]
    | some y => simp [reconstruct, h, ih]

end LexAustralis.TextEdit
