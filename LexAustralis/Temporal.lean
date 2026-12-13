namespace LexAustralis.Temporal

-- Changes are supplied newest effective date first. Zero denotes a tombstone.
structure Change where
  key : Nat
  effective : Nat
  known : Nat
  version : Nat
  deriving Repr, DecidableEq

def eligible (key day asOf : Nat) (c : Change) : Prop :=
  c.key = key ∧ c.effective ≤ day ∧ c.known ≤ asOf

instance (key day asOf : Nat) (c : Change) : Decidable (eligible key day asOf c) := by
  unfold eligible
  infer_instance

def lookup (key day asOf : Nat) : List Change → Option Change
  | [] => none
  | x :: xs => if eligible key day asOf x then some x else lookup key day asOf xs

theorem visible {k d a : Nat} {x : Change} (xs : List Change)
    (h : lookup k d a xs = some x) : eligible k d a x ∧ x ∈ xs := by
  induction xs with
  | nil => simp [lookup] at h
  | cons y ys ih =>
    by_cases e : eligible k d a y
    · simp [lookup, e] at h
      subst x
      exact ⟨e, by simp⟩
    · simp [lookup, e] at h
      exact ⟨(ih h).1, List.mem_cons_of_mem _ (ih h).2⟩

theorem latest {k d a : Nat} {x : Change} (xs : List Change)
    (h : eligible k d a x) : lookup k d a (x :: xs) = some x := by
  simp [lookup, h]

theorem unseen {k d a : Nat} {x : Change} (xs : List Change)
    (h : a < x.known) : lookup k d a (x :: xs) = lookup k d a xs := by
  simp [lookup, eligible, Nat.not_le.mpr h]

theorem pending {k d a : Nat} {x : Change} (xs : List Change)
    (h : d < x.effective) : lookup k d a (x :: xs) = lookup k d a xs := by
  simp [lookup, eligible, Nat.not_le.mpr h]

theorem separate {k d a : Nat} {x : Change} (xs : List Change)
    (h : x.key ≠ k) : lookup k d a (x :: xs) = lookup k d a xs := by
  simp [lookup, eligible, h]

theorem no_resurrection {k d a : Nat} {x : Change} (xs : List Change)
    (h : eligible k d a x) (retired : x.version = 0) :
    (lookup k d a (x :: xs)).map Change.version = some 0 := by
  rw [latest xs h]
  simp [retired]

end LexAustralis.Temporal
