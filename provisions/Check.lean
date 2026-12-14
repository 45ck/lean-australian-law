import LexAustralis.ProvisionsData
open LexAustralis.Provisions

def main : IO Unit := do
  let input ← IO.getStdin
  let output ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let cells := ((line.trimAscii.toString).splitOn "\t").toArray
    let origin := match cells[1]? with
      | some "1" => some true | some "0" => some false | _ => none
    let atDay := (cells[2]?).bind String.toNat?
    let facts : Facts := fun k => (cells[k+3]?).bind fun v => if v == "-" then none else some v
    let result := do
      let i ← (cells[0]?).bind String.toNat?
      let rules ← profiles[i]?
      evaluate origin facts rules
    let rendered := match result with
      | none => "?"
      | some d => s!"{d}:" ++ (match atDay with
        | none => "?"
        | some q => if reached d q then "1" else "0")
    output.putStrLn rendered
