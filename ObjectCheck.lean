import Lean.Environment
import LexAustralis.Library

open Lean

def extractText (e : Expr) : IO String := do
  let .lit (.strVal s) := e | throw (IO.userError "expected literal string")
  return s

/-- Read the compiled values themselves. Do not pass the source strings to the importer. -/
def main (args : List String) : IO Unit := do
  let (plan, nsName) ← match args with
    | [plan] => pure (plan, "LocalLaw")
    | [plan, nsName] => pure (plan, nsName)
    | _ => throw (IO.userError "expected module plan and optional declaration namespace")
  initSearchPath (← findSysroot)
  let lines := (← IO.FS.readFile plan).trimAscii.toString.splitOn "\n"
  let imports := lines.toArray.map fun s =>
    ({module := Name.mkSimple ((s.splitOn " ").headD "")} : Import)
  let env ← importModules imports {} (trustLevel := 0)
  let out ← IO.getStdout
  let mut count := 0
  for line in lines do
    let m :: names := line.splitOn " " | throw (IO.userError "no module")
    let some idx := env.getModuleIdx? (Name.mkSimple m) | throw (IO.userError "missing module")
    for n in names do
      let name := Name.str (Name.mkSimple nsName) n
      unless env.getModuleIdxFor? name == some idx do
        throw (IO.userError s!"wrong module for {name}")
      let some (.defnInfo d) := env.find? name | throw (IO.userError s!"missing {name}")
      unless d.type.isConstOf `LexAustralis.Library.Document &&
          d.value.isAppOfArity `LexAustralis.Library.Document.mk 2 do
        throw (IO.userError "expected document")
      let edition := d.value.getAppArgs[0]!
      unless edition.isAppOfArity `LexAustralis.Library.Edition.mk 3 do
        throw (IO.userError "expected edition")
      let parts := edition.getAppArgs
      let j ← if parts[0]!.isConstOf `LexAustralis.Library.Jurisdiction.cth then pure "C"
        else if parts[0]!.isConstOf `LexAustralis.Library.Jurisdiction.nsw then pure "N"
        else throw (IO.userError "unknown jurisdiction")
      let k ← if parts[1]!.isConstOf `LexAustralis.Library.Kind.primary then pure "P"
        else if parts[1]!.isConstOf `LexAustralis.Library.Kind.secondary then pure "S"
        else throw (IO.userError "unknown kind")
      let id ← extractText parts[2]!
      let body ← extractText d.value.appArg!
      out.write s!"{j} {k} {id} {body.utf8ByteSize}\n".toUTF8
      out.write body.toUTF8
      count := count + 1
  out.flush
  (← IO.getStderr).putStrLn s!"imported {lines.length} {count}"
