import LexAustralis.Observations

open LexAustralis.Observations

def main (args : List String) : IO Unit := do
  let .ok idx := build (← IO.FS.readFile "register/ids.txt")
    (← IO.FS.readFile "register/assents.tsv") (← IO.FS.readFile "dates/events.tsv")
    | throw (IO.userError "inconsistent NSW source records")
  for id in args do
    unless idx.contains id do throw (IO.userError s!"unknown ID {id}")
  for (id,r) in idx.toList do
    if args.isEmpty || args.contains id then
      let fields := [r.locator, some (if r.listed then "listed" else "-"),
        r.bill.map Prod.fst, r.bill.map Prod.snd] ++
        [.assent, .website, .gazette, .deemedS10].map (eventAt r)
      IO.println (String.intercalate "\t" (id :: fields.map (fun x => x.getD "-")))
