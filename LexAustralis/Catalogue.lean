import LexAustralis.Library
import LexAustralis.Catalogue.P0
import LexAustralis.Catalogue.P1
import LexAustralis.Catalogue.P2
import LexAustralis.Catalogue.P3
import LexAustralis.Catalogue.P4
import LexAustralis.Catalogue.P5
import LexAustralis.Catalogue.P6
import LexAustralis.Catalogue.P7
import LexAustralis.Catalogue.P8

namespace LexAustralis.Catalogue
open LexAustralis.Library

def rows : Array String :=
  ([page0, page1, page2, page3, page4, page5, page6, page7, page8].flatMap
    (fun page => page.splitOn "\n")).toArray

def key (e : Edition) (bytes : Nat) : String :=
  let ns := match e.jurisdiction with | .nsw => "N" | .cth => "C"
  let k := match e.kind with | .primary => "P" | .secondary => "S"
  ns ++ k ++ (e.id.drop (origin e.jurisdiction).length).toString ++ " " ++ toString bytes

def agrees (i : Nat) (e : Edition) (n : Nat) : Bool :=
  rows[i]? == some (key e n)

theorem pinned {i n : Nat} {e : Edition} (h : agrees i e n = true) :
    rows[i]? = some (key e n) := eq_of_beq h

end LexAustralis.Catalogue
