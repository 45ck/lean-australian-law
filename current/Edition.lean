/- Metadata gates for comparing a captured text with a Register edition.
These gates cannot establish commencement, validity or a complete statute book. -/
namespace CurrentEdition

structure Observation where
  current : Bool
  inForce : Bool
  registered : Bool
  pending : Bool
  latest : Bool
  sameRegisterId : Bool
  deriving DecidableEq

inductive Assessment where
  | conflict | unregistered | pending | notLatest | absent | present
  deriving DecidableEq, Repr

def assess (o : Observation) : Assessment :=
  if !o.current || !o.inForce then .conflict
  else if !o.registered then .unregistered
  else if o.pending then .pending
  else if !o.latest then .notLatest
  else if o.sameRegisterId then .present else .absent

theorem id_match_requires_all (o : Observation) (h : assess o = .present) :
    o.current = true ∧ o.inForce = true ∧ o.registered = true ∧
    o.pending = false ∧ o.latest = true ∧ o.sameRegisterId = true := by
  cases o with
  | mk a b c d e f =>
    cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases f <;>
      simp_all [assess]

theorem pending_blocks (a b c e f : Bool) :
    assess ⟨a,b,c,true,e,f⟩ ≠ .present := by
  cases a <;> cases b <;> cases c <;> cases e <;> cases f <;> decide

theorem latest_alone_insufficient (c d f : Bool) :
    assess ⟨false,true,c,d,true,f⟩ = .conflict := by rfl

theorem unrelated_edition (a b c d e : Bool) :
    assess ⟨a,b,c,d,e,false⟩ ≠ .present := by
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> decide

theorem exact_identifier_observation : assess ⟨true,true,true,false,true,true⟩ = .present := rfl

def code : Assessment → String
  | .conflict => "filter_conflict"
  | .unregistered => "unregistered_current"
  | .pending => "unincorporated_amendments"
  | .notLatest => "current_not_latest"
  | .absent => "register_id_absent"
  | .present => "register_id_present"

def input (n : Nat) : Observation :=
  ⟨n / 32 % 2 == 1, n / 16 % 2 == 1, n / 8 % 2 == 1,
   n / 4 % 2 == 1, n / 2 % 2 == 1, n % 2 == 1⟩

end CurrentEdition

def main : IO Unit := do
  for n in [0:64] do
    IO.println (CurrentEdition.code (CurrentEdition.assess (CurrentEdition.input n)))
