/- A text is indexed by the edition that supplied it. A collection is not an in-force list. -/
namespace LexAustralis.Library

inductive Jurisdiction where
  | cth | nsw
  deriving Repr, DecidableEq

inductive Kind where
  | primary | secondary
  deriving Repr, DecidableEq

structure Edition where
  jurisdiction : Jurisdiction
  kind : Kind
  id : String
  deriving Repr, DecidableEq

structure Document where
  edition : Edition
  text : String

def origin : Jurisdiction → String
  | .cth => "federal_register_of_legislation:"
  | .nsw => "nsw_legislation:"

def correctId (e : Edition) : Bool :=
  e.id.startsWith (origin e.jurisdiction) && e.id.utf8ByteSize > (origin e.jurisdiction).utf8ByteSize

def decode (e : Edition) (bytes : Nat) (raw : ByteArray) : Option Document :=
  if correctId e = true ∧ raw.size = bytes ∧ 0 < bytes then
    (String.fromUTF8? raw).map (fun t => ⟨e, t⟩)
  else none

theorem decoded {e : Edition} {n : Nat} {b : ByteArray} {d : Document}
    (h : decode e n b = some d) :
    d.edition = e ∧ correctId e = true ∧ b.size = n ∧ 0 < n ∧
      String.fromUTF8? b = some d.text := by
  unfold decode at h
  split at h
  · rename_i valid
    cases hb : String.fromUTF8? b with
    | none => simp [hb] at h
    | some t =>
      simp [hb] at h
      subst d
      exact ⟨rfl, valid.1, valid.2.1, valid.2.2, rfl⟩
  · contradiction

def findEdition (id : Edition) (ds : List Document) : Option Document :=
  ds.find? (fun doc => decide (doc.edition = id))

theorem no_fallback {e : Edition} {ds : List Document} {d : Document}
    (h : findEdition e ds = some d) : d.edition = e := by
  unfold findEdition at h
  have ok := List.find?_some h
  simpa using ok

end LexAustralis.Library
