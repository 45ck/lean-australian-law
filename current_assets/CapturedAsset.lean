/- Binary source assets. These values do not interpret images or state legal rules. -/
namespace BinaryAssets

inductive Encoding where
  | base64
  deriving DecidableEq, Repr

structure Source where
  titleId : String
  registerId : String
  uniqueTypeNumber : Nat
  volumeNumber : Nat
  rectificationVersionNumber : Nat
  memberPath : String
  deriving DecidableEq, Repr

structure Asset where
  source : Source
  mediaType : String
  byteCount : Nat
  sha256 : String
  encoding : Encoding
  payload : String

end BinaryAssets
