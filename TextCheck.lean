import LexAustralis.TextEdit
open LexAustralis.TextEdit

def main : IO Unit := do
  let input ← IO.getStdin
  let mut edits : Array Step := #[]
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    if line == "reset\n" then
      edits := #[]
      continue
    let [kind, before, arg, after] := (line.dropEnd 1).toString.splitOn "\t"
      | throw (IO.userError "bad step")
    let op ← match kind with
      | "insert" => pure Change.insert
      | "amend" => pure .omitLast
      | "replace" => pure .substitute
      | _ => throw (IO.userError "unknown edit")
    edits := edits.push ⟨before,op,arg,after⟩
    match reconstruct "" edits.toList with
    | none => IO.println "rejected"
    | some text => IO.println text
