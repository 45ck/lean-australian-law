import LexAustralis.Reasoning
import LexAustralis.Temporal

open LexAustralis.Reasoning LexAustralis.Temporal

def values : List Evidence := [⟨false,false⟩, ⟨true,false⟩, ⟨false,true⟩, ⟨true,true⟩]

def encode (v : Evidence) : Nat :=
  (if v.pos then 1 else 0) + (if v.neg then 2 else 0)

def machine (f : Facts) (t : Term) : IO Evidence :=
  match execute f (emit t []) [] with
  | some [v] => pure v
  | _ => throw (IO.userError "bad compiler output")

def routeRows : IO Unit := do
  for live in values do
    for a in values do
      for i in values do
        for e in values do
          for o in values do
            let f : Facts := fun k => [a, i, e, o][k]?.getD ⟨false,false⟩
            let v ← machine f conflict
            let u ← machine f (.joint (.atom 0) (.opposite (.atom 1)))
            let b ← machine f (.sources (.atom 2) (.atom 3))
            IO.println s!"{encode live}{encode a}{encode i}{encode e}{encode o} {verdict live v} {encode u} {encode b}"

def decode (s : String) : IO (List Nat) :=
  (s.splitOn " ").mapM fun part =>
    match part.toNat? with
    | some n => pure n
    | none => throw (IO.userError "expected natural number")

def main : IO Unit := do
  routeRows
  let stream ← IO.getStdin
  let mut entries : List Change := []
  repeat
    let line ← stream.getLine
    if line.isEmpty then break
    let nums ← decode line.trimAscii.toString
    match nums with
    | [key, day, known, version] =>
      entries := ⟨key, day, known, version⟩ :: entries
    | [key, day, known] =>
      match lookup key day known entries with
      | some x => IO.println x.version
      | none => IO.println "?"
    | [] => throw (IO.userError "empty")
    | _ => throw (IO.userError "record length")
