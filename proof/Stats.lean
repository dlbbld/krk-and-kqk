import Table

/-! Diagnostics (experiment): figures to compare with the project's graph. -/

def sqName (s : Nat) : String :=
  String.singleton (Char.ofNat (97 + fileOf s)) ++ toString (rankOf s + 1)

def posName (p : Pos) : String := s!"K{sqName p.wk} R{sqName p.r} k{sqName p.bk}"

def stats (_ : Unit) : String := Id.run do
  let t := computeTable ()
  let mut starts := 0
  let mut failing := 0
  let mut maxv := 0
  let mut sum := 0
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
          longest := [posName (dec p).pos]
  let mut counted := 0
  for i in [0:stateCount] do
    if rkOf t i < unknown then counted := counted + 1
  return s!"starts {starts}, failing {failing}, max {maxv}, sum {sum}, counted states {counted}\nfirst failures {firstFail}\na longest start {longest}\ncertified {certified t}"

#eval IO.println (stats ())
