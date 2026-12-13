import Lean.Environment
import LexAustralis.Library
import LexAustralis.Catalogue

open LexAustralis.Library

def parse (line : String) : IO (Edition × Nat) := do
  let [a, k, id, count] := line.trimAscii.toString.splitOn " "
    | throw (IO.userError "invalid frame")
  let some n := count.toNat? | throw (IO.userError "invalid byte length")
  if n > 67108864 || line != s!"{a} {k} {id} {n}\n" then
    throw (IO.userError "noncanonical or oversized frame")
  let j : Jurisdiction ← match a with
    | "C" => pure .cth
    | "N" => pure .nsw
    | _ => throw (IO.userError "unknown jurisdiction")
  let kind : Kind ← match k with
    | "P" => pure .primary
    | "S" => pure .secondary
    | _ => throw (IO.userError "unknown type")
  return (⟨j, kind, id⟩, n)

open Lean

def asValue (d : Document) : Expr :=
  let j := match d.edition.jurisdiction with
    | .cth => `LexAustralis.Library.Jurisdiction.cth
    | .nsw => `LexAustralis.Library.Jurisdiction.nsw
  let k := match d.edition.kind with
    | .primary => `LexAustralis.Library.Kind.primary
    | .secondary => `LexAustralis.Library.Kind.secondary
  let e := mkApp3 (mkConst `LexAustralis.Library.Edition.mk)
    (mkConst j) (mkConst k) (mkStrLit d.edition.id)
  mkApp2 (mkConst `LexAustralis.Library.Document.mk) e (mkStrLit d.text)

/-- Check a closed definition in isolation, with no earlier texts in scope. -/
def kernelCheck (base : Kernel.Environment) (offset : Nat) (doc : Document) : IO Unit := do
  let name := Name.str `LocalLaw s!"d{offset}"
  let val : DefinitionVal := {
    name, type := mkConst `LexAustralis.Library.Document, value := asValue doc
    levelParams := [], safety := .safe, hints := .abbrev
  }
  if offset == 0 then
    let illTyped := Declaration.defnDecl {val with type := mkConst `Nat}
    if let .ok _ := base.addDeclCore 0 4096 illTyped none then
      throw (IO.userError "kernel accepted an invalid document type")
  match base.addDeclCore 0 4096 (.defnDecl val) none with
  | .error _ => throw (IO.userError s!"kernel rejected {name}")
  | .ok checked =>
    let some (.defnInfo stored) := checked.find? name
      | throw (IO.userError "missing definition")
    unless stored.value == val.value && stored.type == val.type do
      throw (IO.userError s!"kernel readback mismatch at {name}")

def main (args : List String) : IO Unit := do
  let kernel := args.head? == some "--kernel"
  let [path] := (if kernel then args.drop 1 else args) | throw (IO.userError "give archive path")
  let base? ← if kernel then do
    initSearchPath (← findSysroot)
    let env ← importModules #[{module := `LexAustralis.Library}] {} (trustLevel := 0)
    pure (some env.toKernelEnv)
  else pure none
  let out ← IO.getStdout
  IO.FS.withFile path .read fun input => do
    let mut cth := 0
    let mut nsw := 0
    let mut total := 0
    let mut offset := 0
    repeat
      let header ← input.getLine
      if header.isEmpty then break
      let (e, size) ← parse header
      unless LexAustralis.Catalogue.agrees (cth + nsw) e size do
        throw (IO.userError "unexpected edition, order or length")
      let data ← input.read size.toUSize
      let some doc := decode e size data | throw (IO.userError s!"invalid document {e.id}")
      if let some base := base? then kernelCheck base offset doc
      offset := offset + header.utf8ByteSize + size
      match doc.edition.jurisdiction with
      | .cth => cth := cth + 1
      | .nsw => nsw := nsw + 1
      total := total + doc.text.utf8ByteSize
      out.write header.toUTF8
      out.write doc.text.toUTF8
    unless cth + nsw == LexAustralis.Catalogue.rows.size do
      throw (IO.userError "missing editions")
    out.flush
    let errors ← IO.getStderr
    if kernel then errors.putStrLn s!"kernel {cth + nsw} wrong-type-rejected"
    errors.putStrLn s!"verified {cth} {nsw} {total}"
