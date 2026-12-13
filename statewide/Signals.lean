/- Parliamentary observations only. No inference of force. -/
namespace Signals

inductive Chamber where
  | both | assembly | council | neither
  deriving DecidableEq

def flag (a b : Bool) : Chamber :=
  match a, b with
  | true, true => .both
  | true, false => .assembly
  | false, true => .council
  | false, false => .neither

theorem either_house (a b : Bool) : flag a b ≠ .neither ↔ a = true ∨ b = true := by
  cases a <;> cases b <;> simp [flag]

inductive Entry where
  | partialAct | wholeAct | absent | noReport
  deriving DecidableEq

abbrev Series := List (String × Entry)

def onDate (d : String) (xs : Series) : Option Entry :=
  ((xs.find? (fun x => x.1 == d))).map Prod.snd

theorem exact_day {d : String} {xs : Series} {result : Entry}
    (h : onDate d xs = some result) : (d, result) ∈ xs := by
  induction xs with
  | nil => simp [onDate] at h
  | cons p xs ih =>
    obtain ⟨t,e⟩ := p
    by_cases eq : t = d
    · subst t
      simp [onDate] at h
      simp [h]
    · right
      apply ih
      simpa [onDate, eq] using h

theorem no_backfill {d : String} {xs : Series} (h : ∀ e, (d, e) ∉ xs) : onDate d xs = none := by
  cases r : onDate d xs with
  | none => rfl
  | some e => exact False.elim (h e (exact_day r))

theorem unknown_stays_unknown (d : String) (xs : Series) :
    onDate d ((d, .noReport) :: xs) = some .noReport := by simp [onDate]

def entry (x : String) : IO Entry := do
  if x == "-" then return .absent
  if x == "?" then return .noReport
  let some p := (x.drop 1).toString.toNat? | throw (IO.userError "page number")
  if p == 0 then throw (IO.userError "page zero")
  if x.startsWith "P" then return .partialAct
  if x.startsWith "W" then return .wholeAct
  throw (IO.userError "unknown label")

def code : Option Entry → String
  | some .partialAct => "P"
  | some .wholeAct => "W"
  | some .absent => "-"
  | some .noReport => "?"
  | none => "*"

end Signals
open Signals

#print axioms Signals.either_house
#print axioms Signals.exact_day
#print axioms Signals.no_backfill
#print axioms Signals.unknown_stays_unknown

def main : IO Unit := do
  let table ← IO.FS.lines "statewide/instruments.tsv"
  for row in table.toList.drop 1 do
    let [uid,_,_,a,_,b] := row.splitOn "\t" | throw (IO.userError "instrument")
    let result := match flag (a == "D") (b == "D") with
      | .assembly => "A"
      | .council => "C"
      | .both => "B"
      | .neither => "-"
    IO.println (uid ++ "\t" ++ result)
  let grid ← IO.FS.lines "statewide/unproclaimed.tsv"
  let days := (grid[0]!.splitOn "\t").drop 2
  for row in grid.toList.drop 1 do
    let title :: _ :: values := row.splitOn "\t" | throw (IO.userError "Act")
    unless values.length == days.length do throw (IO.userError "missing cells")
    let timeline := days.zip (← values.mapM entry)
    for day in days ++ ["2026-12-14"] do
      IO.println (title ++ "\t" ++ day ++ "\t" ++ code (onDate day timeline))
