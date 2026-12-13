import LexAustralis.Start
import LexAustralis.Catalogue

open LexAustralis.Start

def number (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError "need natural")
  return n

def asPortion (s : String) : IO (Option Nat) := do
  if s == "-" then return none
  return some (← number s)

def trigger : String → IO Trigger
  | "assent" => pure .assent
  | "registration" => pure .registration
  | "publication" => pure .publication
  | "making" => pure .making
  | "appointment" => pure .appointment
  | _ => throw (IO.userError "bad event")

def compileRule (tag : String) (day : Nat) : IO Rule := do
  match tag with
  | "fixed" | "fixedPublication" => return .fixed day (tag == "fixedPublication")
  | "portions" => return .byPortion
  | "assent1" => return .relative .assent 1
  | "registration1" => return .relative .registration 1
  | _ => return .relative (← trigger tag) 0

def load (path : String) : IO (Array Rule) := do
  let mut rules := Array.replicate LexAustralis.Catalogue.rows.size Rule.unrecognised
  let mut prev := none
  for line in (← IO.FS.readFile path).trimAscii.toString.splitOn "\n" do
    let [i, _, kind, day, _, _, _, _] := line.splitOn " " | throw (IO.userError "bad entry")
    let n ← number i
    if n >= rules.size || prev.any (· >= n) then throw (IO.userError "program order")
    prev := some n
    rules := rules.set! n (← compileRule kind (← number day))
  return rules

def showDay (d : Option Nat) := (d.map toString).getD "?"

def defaults : IO Unit := do
  for applicable in [none, some false, some true] do
    for absent in [none, some false, some true] do
      for a in [100, 200] do
        for c in [none, some false, some true] do
          IO.println (showDay (fallback applicable absent a (.commonwealthAct c)))
        IO.println (showDay (fallback applicable absent a .commonwealthInstrument))
        for done in [false, true] do
          IO.println (showDay (fallback applicable absent a (.nswAct done none)))
          for d in [a-1, a, a+1, a+27, a+28, a+29] do
            for p in [d-1, d, d+1] do
              IO.println (showDay (fallback applicable absent a (.nswAct done (some (d,p)))))

def express : IO Unit := do
  for valid in [none, some false, some true] do
    for d in [none, some 99, some 100, some 128, some 129] do
      for p in [none, some 98, some 100, some 127, some 128, some 129, some 130] do
        IO.println (showDay (expressNSW valid d p))

def main (args : List String) : IO Unit := do
  if let ["express"] := args then return ← express
  if let ["defaults"] := args then return ← defaults
  let [path] := args | throw (IO.userError "expected program")
  let rules ← load path
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let i :: part :: rest := line.trimAscii.toString.splitOn " " | throw (IO.userError "bad query")
    let n ← number i
    let some rule := rules[n]? | throw (IO.userError "unknown edition")
    let mut facts := []
    for f in rest do
      let [id, event, d, p] := f.splitOn ":" | throw (IO.userError "bad fact")
      facts := (⟨← number id, ← trigger event, ← number d, ← asPortion p⟩ : Fact) :: facts
    IO.println (showDay (evaluate n (← asPortion part) facts rule))
