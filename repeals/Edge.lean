/- Calendar days as positive ordinals. A comparison is conditional on the
   extracted expression applying to this edition and the same subject. -/
namespace Repeal
inductive Edge where
  | first | last | unspecified
  deriving DecidableEq

def cutoff (day : Nat) : Edge → Option Nat
  | .first => some day
  | .last => some (day+1)
  | .unspecified => none

inductive Position where
  | unknown | conflict | earlier | inside | later
  deriving DecidableEq

def position (query : Nat) (start stop : Option Nat) : Position :=
  match start, stop with
  | some s, some e =>
    if e ≤ s then .conflict else if query < s then .earlier
    else if query < e then .inside else .later
  | _, _ => .unknown

theorem before_gap (q : Nat) (stop : Option Nat) : position q none stop = .unknown := rfl

theorem on_day_unknown (q d : Nat) (s : Option Nat) :
    position q s (cutoff d .unspecified) = .unknown := by cases s <;> rfl

theorem first_excluded (s d : Nat) (h : s < d) :
    position d (some s) (cutoff d .first) = .later := by
  simp [position, cutoff, Nat.not_le.mpr h, Nat.not_lt.mpr (Nat.le_of_lt h)]

theorem last_included (s d : Nat) (h : s ≤ d) :
    position d (some s) (cutoff d .last) = .inside := by
  simp [position, cutoff, Nat.not_lt.mpr h, Nat.not_le.mpr (Nat.lt_succ_of_le h)]

theorem reversed (q s e : Nat) (h : e ≤ s) :
    position q (some s) (some e) = .conflict := by simp [position, h]

theorem inside_iff (q s e : Nat) :
    position q (some s) (some e) = .inside ↔ s ≤ q ∧ q < e := by
  simp only [position]
  by_cases h : e ≤ s
  · simp [h] <;> omega
  by_cases j : q < s
  · simp [h,j] <;> omega
  by_cases k : q < e <;> simp [h,j,k] <;> omega

def tag : Position → String
  | .unknown => "unknown"
  | .conflict => "conflict"
  | .earlier => "earlier"
  | .inside => "inside"
  | .later => "later"

def nat (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError "bad ordinal")
  return n
end Repeal
open Repeal

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let [id,k,d,s,q] := line.trimAscii.toString.splitOn " " | throw (IO.userError "bad row")
    let edge ← match k with
      | "start" => pure Edge.first
      | "end" => pure Edge.last
      | "on" => pure Edge.unspecified
      | _ => throw (IO.userError "bad edge")
    let start ← if s == "-" then pure none else pure (some (← nat s))
    let stop := cutoff (← nat d) edge
    let answer := position (← nat q) start stop
    IO.println s!"{id} {(stop.map toString).getD "-"} {tag answer}"
