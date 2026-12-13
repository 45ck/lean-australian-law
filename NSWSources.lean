import Lean.Environment
import LexAustralis.Supplement

open Lean LexAustralis.Supplement

def classifySource (tag : String) : IO Category := do
  match tag with
  | "bill-passed-heading" => pure (.bill .passedHeading)
  | "bill-passed-listing" => pure (.bill .passedListingOnly)
  | "bill-second-print" => pure (.bill .secondPrint)
  | "board" => pure .board
  | "gazette" => pure .gazette
  | _ => throw (IO.userError "unknown source category or bill stage")

def sourceExpr (v : SourceText) : Expr :=
  let tag := match v.category with
    | .bill stage =>
      let s := match stage with
        | .passedHeading => `LexAustralis.Supplement.Stage.passedHeading
        | .passedListingOnly => `LexAustralis.Supplement.Stage.passedListingOnly
        | .secondPrint => `LexAustralis.Supplement.Stage.secondPrint
      mkApp (mkConst `LexAustralis.Supplement.Category.bill) (mkConst s)
    | .board => mkConst `LexAustralis.Supplement.Category.board
    | .gazette => mkConst `LexAustralis.Supplement.Category.gazette
  mkApp4 (mkConst `LexAustralis.Supplement.SourceText.mk) tag
    (mkStrLit v.sourceId) (mkStrLit v.pdfDigest) (mkStrLit v.body)

def checkSource (base : Kernel.Environment) (n : Nat) (v : SourceText) : IO Unit := do
  let name := Name.str `LocalNSW s!"s{n}"
  let val : DefinitionVal := {
    name, type := mkConst `LexAustralis.Supplement.SourceText, value := sourceExpr v
    levelParams := [], safety := .safe, hints := .abbrev
  }
  if n == 0 then
    let broken := Declaration.defnDecl {val with type := mkConst `Nat}
    if let .ok _ := base.addDeclCore 0 4096 broken none then
      throw (IO.userError "accepted wrong source type")
  match base.addDeclCore 0 4096 (.defnDecl val) none with
  | .error _ => throw (IO.userError s!"kernel rejected {name}")
  | .ok checked =>
    let some (.defnInfo stored) := checked.find? name
      | throw (IO.userError "missing source declaration")
    unless stored.value == val.value && stored.type == val.type do
      throw (IO.userError "source readback mismatch")

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected one source archive")
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := `LexAustralis.Supplement}] {} (trustLevel := 0)
  let out ← IO.getStdout
  IO.FS.withFile path .read fun input => do
    let mut counts := #[0, 0, 0, 0, 0]
    let mut total := 0
    let mut n := 0
    repeat
      let line ← input.getLine
      if line.isEmpty then break
      let [tag, id, hash, len] := line.trimAscii.toString.splitOn " "
        | throw (IO.userError "invalid source frame")
      let some size := len.toNat? | throw (IO.userError "invalid length")
      unless line == s!"{tag} {id} {hash} {size}\n" && hash.length == 64 &&
          !id.isEmpty && size > 0 && size <= 67108864 do
        throw (IO.userError "invalid source header")
      let kind ← classifySource tag
      let bytes ← input.read size.toUSize
      unless bytes.size == size do throw (IO.userError "truncated body")
      let some text := String.fromUTF8? bytes | throw (IO.userError "invalid UTF-8")
      let i : Nat := match kind with
        | .bill .passedHeading => 0
        | .bill .passedListingOnly => 1
        | .bill .secondPrint => 2
        | .board => 3
        | .gazette => 4
      checkSource env.toKernelEnv n ⟨kind, id, hash, text⟩
      counts := counts.set! i (counts[i]! + 1)
      n := n + 1
      total := total + text.utf8ByteSize
      out.write line.toUTF8
      out.write text.toUTF8
    if n == 0 then throw (IO.userError "empty archive")
    out.flush
    (← IO.getStderr).putStrLn s!"verified {n} {counts} {total} wrong-type-rejected"
