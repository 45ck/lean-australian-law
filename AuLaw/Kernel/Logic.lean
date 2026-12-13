import AuLaw.Kernel.Basic
import AuLaw.Kernel.Fault

/-!
# Loopholes, as finite models the kernel checks

A loophole is a case the words of a provision fail to deal with as they plainly mean to. Each one here is read from the
official text and written as a small propositional model: atoms (yes/no facts about a case, each tied to the words it
comes from), constraints (what any real case satisfies), and the shape of the fault:

* `gap`: the provision says it deals with a case (`scope`), lists the conditions under which it gives its outcome
  (`branches`), and a case (`witness`) is within its scope, meets the constraints and meets no branch;
* `clash`: two rules both apply to one case (`witness`) and give it incompatible outcomes;
* `never`: a condition no case that meets the constraints can meet (checked over every assignment of the atoms);
* `cycle`: definitions, each defined by the next, that come back to the first.

The kernel checks the model: that the witness is what it is said to be, that the condition can never be met, that the
definitions close a cycle. It does not check that the model is faithful to the words. That rests on the reading, which a
second reading confirmed; each atom quotes the words it stands for, and the generator checked every quote word for word
against the official text. A loophole may also rest on a fault proved from the official structure (a condition that
cites a provision that does not exist or is repealed): then `ok` also checks that fault's evidence.
-/

namespace AuLaw

/-- A formula over numbered atoms. -/
inductive Fm where
  | atom (i : Nat)
  | tt
  | ff
  | neg (a : Fm)
  | conj (a b : Fm)
  | disj (a b : Fm)
  deriving Repr, Inhabited

/-- The truth of a formula in a case: the case gives each atom, by number, its truth value. -/
def Fm.eval (v : List Bool) : Fm → Bool
  | .atom i => v.getD i false
  | .tt => true
  | .ff => false
  | .neg a => !a.eval v
  | .conj a b => a.eval v && b.eval v
  | .disj a b => a.eval v || b.eval v

/-- Every case of `n` atoms. -/
def cases : Nat → List (List Bool)
  | 0 => [[]]
  | n + 1 => (cases n).flatMap fun v => [v ++ [false], v ++ [true]]

/-- A run of definitions, each defined by (among others) the next, the last by the first. -/
def closesCycle (first : String) : List (String × List String) → Bool
  | [] => false
  | [(_, uses)] => uses.contains first
  | (_, uses) :: (t, u) :: rest => uses.contains t && closesCycle first ((t, u) :: rest)

inductive Model where
  | gap (constraints scope : Fm) (branches : List Fm) (witness : List Bool)
  | clash (constraints ruleA ruleB : Fm) (effectA effectB : String) (witness : List Bool)
  | never (constraints cond : Fm)
  | cycle (defs : List (String × List String))
  deriving Repr, Inhabited

/-- The model shows what it says, for a case of `n` atoms. -/
def Model.holds (n : Nat) : Model → Bool
  | .gap c s bs w => w.length == n && c.eval w && s.eval w && bs.all (fun b => !b.eval w)
  | .clash c a b _ _ w => w.length == n && c.eval w && a.eval w && b.eval w
  | .never c p => (cases n).all fun v => !(c.eval v && p.eval v)
  | .cycle ds => match ds with
    | [] => false
    | (t, _) :: _ => closesCycle t ds

/-- The kind of fault each shape of model shows. -/
def Model.kind : Model → FaultKind
  | .gap .. => .gap
  | .clash .. => .contradiction
  | .never .. => .impossibleRule
  | .cycle .. => .circular

structure Atom where
  /-- what the atom says of a case -/
  means : String
  /-- the words of the provision it stands for ("" for a fact of the world) -/
  quote : String
  deriving Repr, Inhabited

/-- Who the fault favours: a taxpayer (tax escaped, or relief the words do not mean to give), the revenue (tax or a
denial the words do not mean), or neither. -/
inductive Gains where
  | taxpayer | revenue | neither
  deriving Repr, DecidableEq, Inhabited

structure Loophole where
  id : String
  title : String
  /-- the provision whose words fail -/
  site : Loc
  /-- the other provisions the model reads -/
  also : List Loc
  atoms : List Atom
  model : Model
  gains : Gains
  /-- faults proved from the official structure that the loophole rests on -/
  rests : List Fault
  /-- one paragraph for a reader -/
  note : String
  deriving Inhabited

/-- Every provision it names exists, the model shows what it says, and every fault it rests on is proved. -/
noncomputable def Loophole.ok (l : Loophole) : Bool :=
  l.site.valid && l.also.all Loc.valid && l.model.holds l.atoms.length && l.rests.all Fault.ok

end AuLaw
