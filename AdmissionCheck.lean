import LexAustralis.Admission
open LexAustralis.Admission
def facts : List Fact := [none, some false, some true]
def val : Fact → String
  | none => "?"
  | some true => "1"
  | some false => "0"

def main : IO Unit := do
  for a in [Actor.board, .legalQualifications, .examinations, .academicExemptions,
      .practicalTrainingExemptions, .accreditation, .curriculum, .quality, .executiveOfficer, .other] do
    for f in facts do
      let (c, d) := continuity a f
      IO.println (val c ++ val d)
  for r in [Regime.newExamination, .admission1989, .practitioners1994, .profession2005, .other] do
    for s in facts do
      for p in facts do
        IO.println (val (correspondence r s p))
  for s in facts do
    for p in facts do
      for c in facts do
        for d in [none, some 19930430, some 19930501, some 19930502] do
          let q := preliminary s p c d
          IO.println (val q ++ if (award q).isSome then "+" else "-")
  for s in facts do
    for a in facts do
      for opt in [none, some Decision.pending, some .declined, some .unconditional, some .conditional] do
        let (flag, res) := relief s a opt
        let letter := match res with
          | none => "-"
          | some .pending => "p"
          | some .declined => "d"
          | some .unconditional => "u"
          | some .conditional => "c"
        IO.println (val flag ++ letter)
  for a in facts do
    IO.println (val (publicationDuty a))
    for b in facts do
      IO.println (val (originalBarrier a b))
      for c in facts do
        for d in facts do
          for e in facts do
            for f in facts do
              IO.println (val (onlineForm a b c d e f))
