import KnightFollowGame

/-! Repetition in Knight Follow games (experiment, not project evidence).
The technique is that of `History.lean` for KRK half-board.

A repetition is equality of the three piece squares and the side to move.
Method memory determines the moves but is invisible to the chess repetition
rule. -/
namespace Kqk.KnightFollow

inductive Turn where | white | black
deriving DecidableEq

structure Ply where
  pos : Pos
  turn : Turn
  mode : Mode

def white (s : St) : Ply := ⟨s.pos, .white, s.mode⟩
def black (m : Mv) : Ply := ⟨m.pos, .black, m.mode⟩

/-- The initial board counts once. Each step appends one actual ply,
including a checkmating White move. -/
inductive Step : Ply → Ply → Prop
  | play (s : St) (m : Mv) (hm : m ∈ permitted s.pos s.mode) : Step (white s) (black m)
  | reply (p : Pos) (mode : Mode) (q : Pos) (hq : q ∈ blackReplies p) :
      Step ⟨p, .black, mode⟩ (white ⟨q, mode⟩)

inductive Path : Nat → Ply → Ply → Prop
  | nil (x : Ply) : Path 0 x x
  | snoc (path : Path n x y) (step : Step y z) : Path (n + 1) x z

def board (x : Ply) : Pos × Turn := (x.pos, x.turn)

/-- Stage 1 begins with a move carrying a toThree, three or four
continuation. It can start with 2.1 or directly in phase three or four
when earlier phases are skipped. The certificate checks that stage 1 is kept. -/
def stage : Mode → Nat
  | .toThree | .three | .four => 1
  | _ => 0

def key (b : Pos × Turn) (phase : Nat) : Nat :=
  let p := b.1
  p.wk + 64 * p.bk + 4096 * p.q + boards * (phase + (if b.2 == .black then 2 else 0))

def vertex (x : Ply) : Nat := key (board x) (stage x.mode)
def vertices := 4 * boards

structure Cert where
  seen : Array Bool
  heights : Array Nat

def height (c : Cert) (x : Ply) : Nat := c.heights.getD (vertex x) 0

/-- Every ply decreases the height, and stage 1 is kept. -/
def drops (c : Cert) (x y : Ply) : Bool :=
  decide (height c y < height c x) && (stage x.mode == 0 || stage x.mode == stage y.mode)

def marked (c : Cert) (s : St) : Bool :=
  decide (enc s < stateCount) && decide (dec (enc s) = s) && c.seen.getD (enc s) false

def repliesOK (c : Cert) (p : Pos) (mode : Mode) : Bool :=
  (blackReplies p).all fun q =>
    marked c ⟨q, mode⟩ && drops c ⟨p, .black, mode⟩ (white ⟨q, mode⟩)

def localCheck (c : Cert) (i : Nat) : Bool :=
  !c.seen.getD i false || (permitted (dec i).pos (dec i).mode).all fun m =>
    drops c (white (dec i)) (black m) && repliesOK c m.pos m.mode

def check (c : Cert) : Bool :=
  allBelow (localCheck c) stateCount &&
  allBelow (fun i => !wtmLegal (dec i).pos || marked c (dec i)) boards

/-- Construct a candidate certificate from the Lean moves. Its correctness
is checked independently by `check`; an incomplete traversal cannot exclude
a legal start or a legal continuation from the theorem. -/
def makeCert (_ : Unit) : Cert := Id.run do
  let mut seen := Array.replicate stateCount false
  let mut queue := #[]
  for i in [0:boards] do
    if wtmLegal (dec i).pos then
      seen := seen.set! i true
      queue := queue.push i
  let mut edges : Array (Nat × Nat) := #[]
  let mut cursor := 0
  while cursor < queue.size do
    let s := dec queue[cursor]!
    cursor := cursor + 1
    let a := vertex (white s)
    for m in permitted s.pos s.mode do
      let b := vertex (black m)
      edges := edges.push (a, b)
      for q in blackReplies m.pos do
        let t : St := ⟨q, m.mode⟩
        edges := edges.push (b, vertex (white t))
        let j := enc t
        if !seen[j]! then
          seen := seen.set! j true
          queue := queue.push j
  let mut heights := Array.replicate vertices 0
  -- Relax the inequalities on projected boards. The cap bounds generator
  -- time if the projection has a cycle. Only the independent check can
  -- certify these heights; the cap is no assumption about play.
  for _ in [0:128] do
    let mut changed := false
    for (a, b) in edges do
      let v := heights[b]! + 1
      if heights[a]! < v then
        heights := heights.set! a v
        changed := true
    if !changed then break
  return ⟨seen, heights⟩

end Kqk.KnightFollow
