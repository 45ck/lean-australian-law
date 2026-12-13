import LexAustralis.Citations
import LexAustralis.Commencement

open LexAustralis

def render (d : Option Nat) : String :=
  match d with
  | none => "unknown"
  | some n => toString n

def main : IO Unit := do
  for (a,b) in citations do
    IO.println s!"edge {a.provision} {b.jurisdiction} {b.version} {b.provision}"
  let dates := [none, some 725491, some 725492, some 725493, some 725614, some 725615, some 725616]
  for a in dates do
    for b in dates do
      IO.println s!"day {render a} {render b} {render (commencement .original81 a b)}"
