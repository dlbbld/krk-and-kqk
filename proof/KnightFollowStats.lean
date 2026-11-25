import KnightFollowGame

/-! Diagnostics (experiment): figures to compare with the project's graph. -/
namespace Kqk.KnightFollow

def sqName (s : Nat) : String :=
  String.singleton (Char.ofNat (97 + fileOf s)) ++ toString (rankOf s + 1)

def posName (p : Pos) : String := s!"K{sqName p.wk} Q{sqName p.q} k{sqName p.bk}"

def stats (_ : Unit) : String := Id.run do
  let t := computeTable ()
  let mut starts := 0
  let mut failing := 0
  let mut maxv := 0
  let mut sum := 0
  let mut atMax := 0
  let mut firstFail : List String := []
  let mut longest : List String := []
  for p in [0:boards] do
    if wtmLegal (dec p).pos then
      starts := starts + 1
      let v := rkOf t p
      if v ≥ unknown then
        failing := failing + 1
        if firstFail.length < 12 then firstFail := s!"{posName (dec p).pos}={v}" :: firstFail
      else
        sum := sum + v
        if v > maxv then
          maxv := v
          atMax := 0
          longest := [posName (dec p).pos]
        if v == maxv then atMax := atMax + 1
  let mut counted := 0
  for i in [0:stateCount] do
    if rkOf t i < unknown then counted := counted + 1
  return s!"starts {starts}, failing {failing}, max {maxv}, starts at max {atMax}, sum {sum}, counted states {counted}\nfirst failures {firstFail}\na longest start {longest}"

#eval IO.println (stats ())

/-- A longest game from `start`, as UCI moves: at each turn the permitted
move, and then the reply, with the greatest remaining count. -/
def longestLine (start : Pos) : List String := Id.run do
  let t := computeTable ()
  let mut s : St := ⟨start, .start⟩
  let mut out : List String := []
  for _ in [0:60] do
    let ms := permitted s.pos s.mode
    let best := ms.foldl (fun (acc : Option Mv) m =>
      match acc with
      | none => some m
      | some a => if moveValue t s m > moveValue t s a then some m else some a) none
    match best with
    | none => break
    | some m =>
      let name := if m.pos.wk != s.pos.wk then sqName s.pos.wk ++ sqName m.pos.wk
        else sqName s.pos.q ++ sqName m.pos.q
      out := out ++ [name]
      if isMate m.pos then break
      let rs := blackReplies m.pos
      let reply := rs.foldl (fun (acc : Option Pos) q =>
        match acc with
        | none => some q
        | some a => if rkOf t (enc ⟨q, m.mode⟩) > rkOf t (enc ⟨a, m.mode⟩) then some q else some a) none
      match reply with
      | none => break
      | some q =>
        out := out ++ [sqName m.pos.bk ++ sqName q.bk]
        s := ⟨q, m.mode⟩
  return out

#eval IO.println (longestLine ⟨sq 1 0, sq 3 1, sq 0 0⟩)

/-- For the comparison with the project's graph: the table to
`kf-table.bin`, one byte per state number, and every move and reply of every
counted state to `kf-edges.txt`: state, White's move (from, to), Black's
move (from, to), next state; `- - -` after a mating move. -/
def dump : IO Unit := do
  let t := computeTable ()
  let mut b := ByteArray.emptyWithCapacity stateCount
  for i in [0:stateCount] do
    b := b.push (UInt8.ofNat (rkOf t i))
  IO.FS.writeBinFile "kf-table.bin" b
  let h ← IO.FS.Handle.mk "kf-edges.txt" .write
  let mut lines := 0
  for i in [0:stateCount] do
    if rkOf t i < unknown then
      let s := dec i
      let mut out := ""
      for m in permitted s.pos s.mode do
        let (a, c) := if m.pos.wk != s.pos.wk then (s.pos.wk, m.pos.wk) else (s.pos.q, m.pos.q)
        if isMate m.pos then
          out := out ++ s!"{i} {a} {c} - - -\n"
          lines := lines + 1
        else
          for q in blackReplies m.pos do
            out := out ++ s!"{i} {a} {c} {m.pos.bk} {q.bk} {enc ⟨q, m.mode⟩}\n"
            lines := lines + 1
      h.putStr out
  IO.println s!"wrote {b.size} bytes and {lines} lines"

end Kqk.KnightFollow
