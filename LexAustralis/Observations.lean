import LexAustralis.Catalogue
import Std.Data.TreeMap

namespace LexAustralis.Observations

inductive EventKind where
  | assent | gazette | website | deemedS10
  deriving DecidableEq, Repr

structure Event where
  kind : EventKind
  day : String
  deriving Repr

structure Record where
  locator : Option String := none
  listed : Bool := false
  bill : Option (String × String) := none
  event : Option Event := none

inductive Evidence where
  | historical (locator : String)
  | discovery
  | parliamentary (day bill : String)
  | dated (event : Event)

def add (row : Record) : Evidence → Record
  | .historical d => {row with locator := some d}
  | .discovery => {row with listed := true}
  | .parliamentary d b => {row with bill := some (d, b)}
  | .dated e => {row with event := some e}

theorem preserve_locator (r : Record) (e : Event) :
    (add r (.dated e)).locator = r.locator := rfl

theorem discovery_preserves_evidence (r : Record) :
    (add r .discovery).event = r.event ∧
    (add r .discovery).bill = r.bill ∧
    (add r .discovery).locator = r.locator := ⟨rfl, rfl, rfl⟩

def eventAt (r : Record) (k : EventKind) : Option String := do
  let e ← r.event
  if e.kind = k then some e.day else none

theorem exact_kind {r : Record} {k : EventKind} {day : String}
    (h : eventAt r k = some day) : r.event = some ⟨k, day⟩ := by
  cases r with
  | mk l a b e =>
    cases e with
    | none => simp [eventAt] at h
    | some data =>
      obtain ⟨t,d⟩ := data
      by_cases eq : t = k
      · subst t
        simp [eventAt] at h
        simp [h]
      · simp [eventAt, eq] at h

abbrev Index := Std.TreeMap String Record

def put (idx : Index) (id : String) (e : Evidence) : Except String Index := do
  let r := idx.getD id {}
  let seen := match e with
    | .historical _ => r.locator.isSome
    | .discovery => r.listed
    | .parliamentary .. => r.bill.isSome
    | .dated _ => r.event.isSome
  if seen || id.isEmpty then throw s!"empty or duplicate source key {id}"
  return idx.insert id (add r e)

def build (ids bills dates : String) : Except String Index := do
  let mut idx : Index := {}
  for key in LexAustralis.Catalogue.rows do
    if key.startsWith "N" then
      let [address, _] := key.splitOn " " | throw "bad archive"
      let [locator, id] := (address.drop 2).toString.splitOn "/" | throw "bad address"
      idx ← put idx id (.historical locator)
  for id in ids.trimAscii.toString.splitOn "\n" do
    idx ← put idx id .discovery
  for line in (bills.trimAscii.toString.splitOn "\n").drop 1 do
    let [id, day, bill] := line.splitOn "\t" | throw "bad bill"
    idx ← put idx id (.parliamentary day bill)
  for line in dates.trimAscii.toString.splitOn "\n" do
    let [id, locator, tag, day] := line.splitOn "\t" | throw "bad event"
    unless (idx.getD id {}).locator == some locator do throw s!"unmatched document {id}"
    let kind ← match tag with
      | "assent" => pure EventKind.assent
      | "website" => pure .website
      | "gazette" => pure .gazette
      | "deemedS10" => pure .deemedS10
      | _ => throw "unknown event"
    idx ← put idx id (.dated ⟨kind, day⟩)
  return idx

end LexAustralis.Observations
