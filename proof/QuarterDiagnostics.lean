import QuarterGraph

/-! Diagnostics for independently comparing all reachable complete moves and depths. -/
namespace Quarter

@[noinline] private def encodeValues (states values : Array Nat) : ByteArray := Id.run do
  let mut bytes : ByteArray := ⟨Array.replicate capacity 255⟩
  for i in states do
    bytes := bytes.set! i (UInt8.ofNat values[i]!)
  return bytes

def dump : IO Unit := do
  let g := enumerate ()
  IO.FS.writeBinFile "quarter-table.bin" (encodeValues g.states (levels capacity 1 g.rounds))
  let out ← IO.FS.Handle.mk "quarter-edges.txt" .write
  for i in g.states do
    let s := decode i
    let mut lines := ""
    for m in permitted s.pos s.mem do
      let (a,b) := if s.pos.r != m.pos.r then (s.pos.r,m.pos.r) else (s.pos.wk,m.pos.wk)
      if isMate m.pos then lines := lines ++ s!"{i} {a} {b} - - -\n"
      else for q in blackReplies m.pos do
        lines := lines ++ s!"{i} {a} {b} {s.pos.bk} {q.bk} {index ⟨q,m.next⟩}\n"
    out.putStr lines
  IO.println s!"Reached {g.states.size} white-to-move states."

end Quarter
