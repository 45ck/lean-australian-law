/- The type records how the text was obtained. No constructor asserts legal force. -/
namespace LexAustralis.Supplement

inductive Stage where
  | passedHeading
  | passedListingOnly
  | secondPrint

inductive Category where
  | bill (stage : Stage)
  | board
  | gazette

structure SourceText where
  category : Category
  sourceId : String
  pdfDigest : String
  body : String

end LexAustralis.Supplement
