import Lean.Environment
import Lean.Data.Json
import CapturedAsset

open Lean

def stringValue (e : Expr) : IO String := do
  let .lit (.strVal s) := e | throw (IO.userError "expected asset string literal")
  return s

def natValue (e : Expr) : IO Nat := do
  if e.isAppOfArity `OfNat.ofNat 3 then
    let args := e.getAppArgs
    unless args[0]!.isConstOf `Nat && args[2]!.isAppOfArity `instOfNatNat 1 do
      throw (IO.userError "expected standard natural numeral")
    let .lit (.natVal n) := args[1]! | throw (IO.userError "expected numeral argument")
    let .lit (.natVal instanceN) := args[2]!.appArg! |
      throw (IO.userError "expected numeral instance argument")
    unless n == instanceN do throw (IO.userError "numeral instance mismatch")
    return n
  else
    let .lit (.natVal n) := e | throw (IO.userError "expected asset natural literal")
    return n

/-- Read stored constructors from compiled modules, without receiving expected payloads. -/
def main (args : List String) : IO Unit := do
  let [plan, namespaceName] := args | throw (IO.userError "expected module plan and namespace")
  initSearchPath (← findSysroot)
  let lines := (← IO.FS.readFile plan).trimAscii.toString.splitOn "\n"
  let imports := lines.toArray.map fun s =>
    ({module := Name.mkSimple ((s.splitOn " ").headD "")} : Import)
  let env ← importModules imports {} (trustLevel := 0)
  let out ← IO.getStdout
  let mut count := 0
  for line in lines do
    let moduleName :: names := line.splitOn " " | throw (IO.userError "empty asset module plan")
    let some idx := env.getModuleIdx? (Name.mkSimple moduleName) |
      throw (IO.userError "asset module missing")
    for shortName in names do
      let name := Name.str (Name.mkSimple namespaceName) shortName
      unless env.getModuleIdxFor? name == some idx do
        throw (IO.userError s!"wrong asset module for {name}")
      let some (.defnInfo d) := env.find? name | throw (IO.userError "asset declaration missing")
      unless d.type.isConstOf `BinaryAssets.Asset &&
          d.value.isAppOfArity `BinaryAssets.Asset.mk 6 do
        throw (IO.userError "expected typed binary asset")
      let fields := d.value.getAppArgs
      unless fields[0]!.isAppOfArity `BinaryAssets.Source.mk 6 do
        throw (IO.userError "expected typed asset source")
      unless fields[4]!.isConstOf `BinaryAssets.Encoding.base64 do
        throw (IO.userError "expected explicit base64 encoding")
      let src := fields[0]!.getAppArgs
      let row := Json.mkObj [
        ("titleId", .str (← stringValue src[0]!)),
        ("registerId", .str (← stringValue src[1]!)),
        ("uniqueTypeNumber", toJson (← natValue src[2]!)),
        ("volumeNumber", toJson (← natValue src[3]!)),
        ("rectificationVersionNumber", toJson (← natValue src[4]!)),
        ("memberPath", .str (← stringValue src[5]!)),
        ("mediaType", .str (← stringValue fields[1]!)),
        ("byteCount", toJson (← natValue fields[2]!)),
        ("sha256", .str (← stringValue fields[3]!)),
        ("encoding", .str "base64"),
        ("payload", .str (← stringValue fields[5]!))]
      out.putStrLn row.compress
      count := count + 1
  out.flush
  (← IO.getStderr).putStrLn s!"assets imported {lines.length} {count}"
