import LexAustralis.Transitions
import LexAustralis.Library

open LexAustralis.Transitions

def states : List Fact := [none, some false, some true]

def subjects : List Subject :=
  [.revival, .earlierOperation, .accrued, .penalty, .proceedings,
   .proofOfPastAct, .savedInterest, .amendmentOrValidation, .earlierSaving]

def tag : Result → String
  | .unknown => "unknown"
  | .specific => "specific"
  | .outside => "outside"
  | .noRevival => "noRevival"
  | .preserved => "preserved"
  | .continues => "continues"
  | .replacement => "replacement"
  | .temporallyCovered => "temporallyCovered"
  | .oldEmployerExcluded => "oldEmployerExcluded"

def main : IO Unit := do
  for a in [Area.cth, .nsw] do
    for s in subjects do
      for scope in states do
        for exception in states do
          for qualified in states do
            IO.println (tag (savings a s scope exception qualified))
  for d in [:5] do
    for r in [:5] do
      for s in [:5] do
        for linked in states do
          for contrary in states do
            IO.println (tag (substitution d r s linked contrary))
  for d in [:5] do
    for start in [:5] do
      for other in states do
        for eligible in states do
          IO.println (tag (partTwo d start other eligible))
  let stream ← IO.getStdin
  let mut ed : Edition := fun _ => none
  repeat
    let s ← stream.getLine
    if s.isEmpty then break
    let [old, new] := s.trimAscii.toString.splitOn " " | throw (IO.userError "patch record")
    let opt : String → Option String := fun x => if x == "-" then none else some x
    let p : Patch := ⟨0, opt old, opt new⟩
    match batch ed [p] with
    | none => IO.println "rejected"
    | some changed =>
      IO.println ((changed 0).getD "-")
      ed := changed
