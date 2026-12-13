import LexAustralis.Start
import LexAustralis.TextEdit
import LexAustralis.Admission
import LexAustralis.Supplement
import LexAustralis.Observations
import LexAustralis.Catalogue
import LexAustralis.Transitions
import LexAustralis.Reasoning
import LexAustralis.Temporal
import AuLaw
import LexAustralis.Commencement
import LexAustralis.Citations

namespace LexAustralis
open AuLaw

theorem commonwealth_references :
    ∀ r ∈ Act.C1901A00002.Refs0.refs,
      r.src.sec.has r.src.path = true ∧ r.dst.sec.live r.dst.path = true :=
  Ref.all_sound Act.C1901A00002.Refs0.refs_ok

theorem commonwealth_count : Act.C1901A00002.Refs0.refs.length = 64 := by decide +kernel

theorem status_examples :
    Act.C1901A00002.«15AA».live "" = true ∧
    Act.C1901A00002.«15AB».live "1/b/i" = true ∧
    Act.C1901A00002.«14».live "" = false ∧
    Const.«109».live "" = true := by decide +kernel

end LexAustralis
