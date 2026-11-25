import Table

/-! Diagnostics (experiment): write the table, one byte per state number,
to `table.bin` for comparison with the project's exported graph. -/

#eval do
  let t := computeTable ()
  let mut b := ByteArray.emptyWithCapacity stateCount
  for i in [0:stateCount] do
    b := b.push (UInt8.ofNat (rkOf t i))
  IO.FS.writeBinFile "table.bin" b
  IO.println s!"wrote {b.size} bytes"

/-- Every move and reply of every counted state, to `edges.txt`:
state, White's move (from, to), Black's move (from, to), next state;
`- - -` after a mating move. -/
def dumpEdges : IO Unit := do
  let t := computeTable ()
  let h ← IO.FS.Handle.mk "edges.txt" .write
  let mut lines := 0
  for i in [0:stateCount] do
    if rkOf t i < unknown then
      let s := dec i
      let mut out := ""
      for m in permitted s.pos s.mode do
        let (a, b) := if m.pos.wk != s.pos.wk then (s.pos.wk, m.pos.wk) else (s.pos.r, m.pos.r)
        if isMate m.pos then
          out := out ++ s!"{i} {a} {b} - - -\n"
          lines := lines + 1
        else
          for q in blackReplies m.pos do
            out := out ++ s!"{i} {a} {b} {m.pos.bk} {q.bk} {enc ⟨q, m.mode⟩}\n"
            lines := lines + 1
      h.putStr out
  IO.println s!"wrote {lines} lines"

#eval dumpEdges
