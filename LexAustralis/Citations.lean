import AuLaw.Kernel.Basic

namespace LexAustralis

-- The final column of each triple is a path in the selected historical edition.
structure Address where
  jurisdiction : String
  version : String
  provision : String
  deriving DecidableEq, Repr

def nsw (p : String) : Address := ⟨"NSW", "act-1987-015@2024-11-05", p⟩
def federal (p : String) : Address := ⟨"Cth", "C2004A02993@as-made", p⟩

def inventory : List Address :=
  [nsw "2(2)", nsw "2(4)(b)", nsw "5(6)", nsw "24", nsw "28", nsw "29",
   nsw "30", nsw "30B", nsw "33", nsw "42", nsw "43", nsw "69A", nsw "75",
   nsw "80", federal "2(2)"]

def citations : List (Address × Address) :=
  (nsw "2(4)(b)", federal "2(2)") ::
  ["24", "28", "29", "30", "30B", "33", "42", "43", "69A", "75", "80"].map
    (fun s => (nsw "5(6)", nsw s))

def indexed (index : List Address) (edge : Address × Address) : Bool :=
  decide (edge.1 ∈ index) && decide (edge.2 ∈ index)

theorem historical_citations : citations.all (indexed inventory) = true := by decide +kernel

theorem historical_count : citations.length = 12 := rfl

theorem missing_commonwealth :
    indexed [nsw "2(4)(b)", nsw "2(2)"] (nsw "2(4)(b)", federal "2(2)") = false := by decide

end LexAustralis
