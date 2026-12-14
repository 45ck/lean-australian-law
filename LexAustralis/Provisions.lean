/- Source-scoped commencement of an original enactment unit.
   Membership and original-unit provenance are inputs, not findings of this model. -/
namespace LexAustralis.Provisions

inductive Truth where
  | no | yes | unknown
  deriving BEq, DecidableEq, Repr

namespace Truth

def negate : Truth → Truth
  | .no => .yes | .yes => .no | .unknown => .unknown

def both : Truth → Truth → Truth
  | .no, _ | _, .no => .no
  | .yes, .yes => .yes
  | _, _ => .unknown

def either : Truth → Truth → Truth
  | .yes, _ | _, .yes => .yes
  | .no, .no => .no
  | _, _ => .unknown

end Truth

inductive Scope where
  | every
  | eq (field : Nat) (value : String)
  | both (left right : Scope)
  | either (left right : Scope)
  | except (excluded : Scope)
  deriving Repr

abbrev Facts := Nat → Option String

def judge (facts : Facts) : Scope → Truth
  | .every => .yes
  | .eq k v => match facts k with
    | none => .unknown
    | some x => if x = v then .yes else .no
  | .both a b => (judge facts a).both (judge facts b)
  | .either a b => (judge facts a).either (judge facts b)
  | .except a => (judge facts a).negate

structure Rule where
  scope : Scope
  day : Option Nat

-- An unknown membership, blocked original provision, or contradictory day withholds a result.
def collect (facts : Facts) : List Rule → Option (List Nat)
  | [] => some []
  | r :: rest => match judge facts r.scope with
    | .unknown => none
    | .no => collect facts rest
    | .yes => do
      let d ← r.day
      let ds ← collect facts rest
      return d :: ds

def agree : List Nat → Option Nat
  | [] => none
  | d :: ds => if ds.all (· == d) then some d else none

def supportedDomain (facts : Facts) : Bool :=
  facts 0 == some "body" || facts 0 == some "schedule"

def evaluate (original : Option Bool) (facts : Facts) (rules : List Rule) : Option Nat :=
  if original = some true ∧ supportedDomain facts = true then (collect facts rules).bind agree else none

-- An appointment date is not a claim that a provision is currently in force.
def reached (day query : Nat) : Bool := day ≤ query

theorem no_origin (facts : Facts) (rules : List Rule) :
    evaluate none facts rules = none := by simp [evaluate]

theorem later_origin (facts : Facts) (rules : List Rule) :
    evaluate (some false) facts rules = none := by simp [evaluate]

theorem original_required (o : Option Bool) (facts : Facts) (rules : List Rule) (d : Nat)
    (h : evaluate o facts rules = some d) : o = some true := by
  by_cases ho : o = some true
  · exact ho
  · simp [evaluate, ho] at h

theorem unknown_field (facts : Facts) (k : Nat) (v : String) (h : facts k = none) :
    judge facts (.eq k v) = .unknown := by simp [judge,h]

theorem exclusion_wins (facts : Facts) (scope : Scope)
    (h : judge facts scope = .yes) : judge facts (.except scope) = .no := by
  simp [judge,h,Truth.negate]

theorem exclusion_unknown (facts : Facts) (scope : Scope)
    (h : judge facts scope = .unknown) : judge facts (.except scope) = .unknown := by
  simp [judge,h,Truth.negate]

theorem unknown_withholds (facts : Facts) (r : Rule) (rest : List Rule)
    (h : judge facts r.scope = .unknown) : collect facts (r :: rest) = none := by
  simp [collect,h]

theorem never_commenced (facts : Facts) (scope : Scope) (rest : List Rule)
    (h : judge facts scope = .yes) : collect facts (⟨scope,none⟩ :: rest) = none := by
  simp [collect,h]

theorem agreement (d : Nat) (ds : List Nat) :
    agree ds = some d ↔ ds ≠ [] ∧ ∀ x ∈ ds, x = d := by
  cases ds with
  | nil => simp [agree]
  | cons y ys =>
    by_cases h : y = d
    · subst y; simp [agree]
    · simp [agree,h]

theorem conflict (a b : Nat) (rest : List Nat) (h : a ≠ b) :
    agree (a :: b :: rest) = none := by simp [agree,Ne.symm h]

theorem result_supported (o : Option Bool) (facts : Facts) (rules : List Rule) (d : Nat)
    (h : evaluate o facts rules = some d) :
    o = some true ∧ ∃ ds, collect facts rules = some ds ∧ ds ≠ [] ∧ ∀ x ∈ ds, x = d := by
  have origin := original_required o facts rules d h
  have support : supportedDomain facts = true := by
    by_cases hs : supportedDomain facts = true
    · exact hs
    · simp [evaluate, hs] at h
  refine ⟨origin, ?_⟩
  cases c : collect facts rules with
  | none => simp [evaluate, origin, support, c] at h
  | some ds =>
    refine ⟨ds,rfl,?_⟩
    exact (agreement d ds).mp (by simpa [evaluate, origin, support, c] using h)

theorem commencement_boundary (d : Nat) : reached d d = true := by simp [reached]

theorem before_commencement (d q : Nat) (h : q < d) : reached d q = false := by
  simp [reached]; omega

theorem collected_member (facts : Facts) (rules : List Rule) (ds : List Nat) (d : Nat)
    (h : collect facts rules = some ds) (hd : d ∈ ds) :
    ∃ r ∈ rules, judge facts r.scope = .yes ∧ r.day = some d := by
  induction rules generalizing ds with
  | nil => simp [collect] at h; subst ds; simp at hd
  | cons r rest ih =>
    cases hm : judge facts r.scope with
    | unknown => simp [collect,hm] at h
    | no =>
      simp [collect,hm] at h
      obtain ⟨w,hw,ht,hday⟩ := ih ds h hd
      exact ⟨w,List.mem_cons_of_mem r hw,ht,hday⟩
    | yes =>
      cases hr : r.day with
      | none => simp [collect,hm,hr] at h
      | some a =>
        cases hc : collect facts rest with
        | none => simp [collect,hm,hr,hc] at h
        | some tail =>
          simp [collect,hm,hr,hc] at h
          subst ds
          simp only [List.mem_cons] at hd
          rcases hd with hda | hdt
          · subst d; exact ⟨r,List.mem_cons_self,hm,hr⟩
          · obtain ⟨w,hw,ht,hday⟩ := ih tail hc hdt
            exact ⟨w,List.mem_cons_of_mem r hw,ht,hday⟩

theorem returned_rule (o : Option Bool) (facts : Facts) (rules : List Rule) (d : Nat)
    (h : evaluate o facts rules = some d) :
    ∃ r ∈ rules, judge facts r.scope = .yes ∧ r.day = some d := by
  obtain ⟨_,ds,hc,hne,hall⟩ := result_supported o facts rules d h
  cases ds with
  | nil => contradiction
  | cons x xs =>
    have hx : x = d := hall x List.mem_cons_self
    apply collected_member facts rules (x :: xs) d hc
    rw [← hx]
    exact List.mem_cons_self

theorem heading_withheld (o : Option Bool) (facts : Facts) (rules : List Rule)
    (h : facts 0 = some "heading") : evaluate o facts rules = none := by
  simp [evaluate, supportedDomain, h]

theorem missing_domain (o : Option Bool) (facts : Facts) (rules : List Rule)
    (h : facts 0 = none) : evaluate o facts rules = none := by
  simp [evaluate, supportedDomain, h]

end LexAustralis.Provisions
