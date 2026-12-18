// Independent implementation of the "random winning play" measure for KQK and KRK.
// Written only from the specification in decisions/random-measure.md.
// Squares a1=0 .. h8=63, index = rank*8 + file.

use std::collections::{BinaryHeap, HashMap, HashSet};
use std::cmp::Reverse;
use std::hash::{BuildHasherDefault, Hasher};
use std::ops::{Add, Div, Mul, Sub};
use std::time::Instant;

// ---------------- small fast hasher ----------------
#[derive(Default)]
struct FxH(u64);
impl Hasher for FxH {
    fn finish(&self) -> u64 { self.0 }
    fn write(&mut self, bytes: &[u8]) { for &b in bytes { self.write_u64(b as u64); } }
    fn write_u32(&mut self, i: u32) { self.write_u64(i as u64); }
    fn write_u64(&mut self, i: u64) { self.0 = (self.0.rotate_left(5) ^ i).wrapping_mul(0x9E3779B97F4A7C15); }
}
type FxBuild = BuildHasherDefault<FxH>;
type FxMap<K, V> = HashMap<K, V, FxBuild>;
type FxSet<K> = HashSet<K, FxBuild>;

// ---------------- board helpers ----------------
fn file(s: usize) -> i32 { (s % 8) as i32 }
fn rank(s: usize) -> i32 { (s / 8) as i32 }
fn sq(f: i32, r: i32) -> usize { (r * 8 + f) as usize }
fn on(f: i32, r: i32) -> bool { (0..8).contains(&f) && (0..8).contains(&r) }
fn adj(a: usize, b: usize) -> bool {
    a != b && (file(a) - file(b)).abs() <= 1 && (rank(a) - rank(b)).abs() <= 1
}
const KDIRS: [(i32, i32); 8] = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)];
const RDIRS: [(i32, i32); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];

#[derive(Clone, Copy, PartialEq, Debug)]
enum Piece { Queen, Rook }
fn dirs(p: Piece) -> &'static [(i32, i32)] { match p { Piece::Queen => &KDIRS, Piece::Rook => &RDIRS } }

// Does a slider of type pc on `from` attack `target`, with only `blocker` on the board as obstacle?
fn attacks(pc: Piece, from: usize, target: usize, blocker: usize) -> bool {
    for &(df, dr) in dirs(pc) {
        let (mut f, mut r) = (file(from) + df, rank(from) + dr);
        while on(f, r) {
            let s = sq(f, r);
            if s == target { return true; }
            if s == blocker { break; }
            f += df; r += dr;
        }
    }
    false
}

fn idx(wk: usize, p: usize, bk: usize) -> usize { (wk << 12) | (p << 6) | bk }
fn unidx(i: usize) -> (usize, usize, usize) { (i >> 12, (i >> 6) & 63, i & 63) }
const N: usize = 1 << 18;

fn sym(t: usize, s: usize) -> usize {
    let (f, r) = (file(s), rank(s));
    let (f2, r2) = match t {
        0 => (f, r), 1 => (7 - f, r), 2 => (f, 7 - r), 3 => (7 - f, 7 - r),
        4 => (r, f), 5 => (7 - r, f), 6 => (r, 7 - f), _ => (7 - r, 7 - f),
    };
    sq(f2, r2)
}
fn canon(i: usize) -> usize {
    let (a, b, c) = unidx(i);
    (0..8).map(|t| idx(sym(t, a), sym(t, b), sym(t, c))).min().unwrap()
}
fn name(s: usize) -> String {
    format!("{}{}", (b'a' + file(s) as u8) as char, rank(s) + 1)
}

// position validity (distinct squares, kings non-adjacent)
fn basic_ok(wk: usize, p: usize, bk: usize) -> bool { wk != p && wk != bk && p != bk && !adj(wk, bk) }
fn legal_w(pc: Piece, i: usize) -> bool {
    let (wk, p, bk) = unidx(i);
    basic_ok(wk, p, bk) && !attacks(pc, p, bk, wk)
}
fn legal_b(i: usize) -> bool { let (wk, p, bk) = unidx(i); basic_ok(wk, p, bk) }

// White moves from a legal White-to-move position: list of resulting Black-to-move indices (with SAN-ish name)
fn white_moves(pc: Piece, i: usize) -> Vec<(usize, String)> {
    let (wk, p, bk) = unidx(i);
    let mut v = Vec::new();
    for &(df, dr) in &KDIRS {
        let (f, r) = (file(wk) + df, rank(wk) + dr);
        if !on(f, r) { continue; }
        let t = sq(f, r);
        if t == p || t == bk || adj(t, bk) { continue; }
        v.push((idx(t, p, bk), format!("K{}", name(t))));
    }
    let letter = if pc == Piece::Queen { "Q" } else { "R" };
    for &(df, dr) in dirs(pc) {
        let (mut f, mut r) = (file(p) + df, rank(p) + dr);
        while on(f, r) {
            let t = sq(f, r);
            if t == wk || t == bk { break; }
            v.push((idx(wk, t, bk), format!("{}{}", letter, name(t))));
            f += df; r += dr;
        }
    }
    v
}

// Black replies from a Black-to-move position: (non-capture results as White-to-move indices, capture available?)
fn black_moves(pc: Piece, i: usize) -> (Vec<usize>, bool) {
    let (wk, p, bk) = unidx(i);
    let mut v = Vec::new();
    let mut cap = false;
    for &(df, dr) in &KDIRS {
        let (f, r) = (file(bk) + df, rank(bk) + dr);
        if !on(f, r) { continue; }
        let t = sq(f, r);
        if t == wk || adj(t, wk) { continue; }
        if t == p { cap = true; continue; } // capture of an unprotected piece
        if attacks(pc, p, t, wk) { continue; } // black king removed from board: only wk blocks
        v.push(idx(wk, p, t));
    }
    (v, cap)
}

const UNK: u8 = 255;
struct Table { pc: Piece, dtm_w: Vec<u8>, dtm_b: Vec<u8> }

fn build_table(pc: Piece) -> Table {
    let mut dtm_w = vec![UNK; N];
    let mut dtm_b = vec![UNK; N];
    let mut draw_b = vec![false; N];
    let lw: Vec<bool> = (0..N).map(|i| legal_w(pc, i)).collect();
    let lb: Vec<bool> = (0..N).map(legal_b).collect();
    let bm: Vec<(Vec<usize>, bool)> = (0..N).map(|i| if lb[i] { black_moves(pc, i) } else { (vec![], false) }).collect();
    let wm: Vec<Vec<usize>> = (0..N).map(|i| if lw[i] { white_moves(pc, i).into_iter().map(|x| x.0).collect() } else { vec![] }).collect();
    for i in 0..N {
        if !lb[i] { continue; }
        let (wk, p, bk) = unidx(i);
        let check = attacks(pc, p, bk, wk);
        let (ref v, cap) = bm[i];
        if cap { draw_b[i] = true; continue; }
        if v.is_empty() { if check { dtm_b[i] = 0; } else { draw_b[i] = true; } }
        // sanity: every non-capture reply must be a legal White-to-move position
        for &w in v { assert!(lw[w]); }
    }
    let mut d: u8 = 1;
    loop {
        let mut added = 0;
        for i in 0..N {
            if lw[i] && dtm_w[i] == UNK && wm[i].iter().any(|&b| dtm_b[b] == d - 1) { dtm_w[i] = d; added += 1; }
        }
        for i in 0..N {
            if !lb[i] || draw_b[i] || dtm_b[i] != UNK { continue; }
            let v = &bm[i].0;
            if v.iter().all(|&w| dtm_w[w] != UNK) {
                let m = v.iter().map(|&w| dtm_w[w]).max().unwrap();
                assert_eq!(m, d);
                dtm_b[i] = d; added += 1;
            }
        }
        if added == 0 { break; }
        d += 1;
    }
    let legal = lw.iter().filter(|&&x| x).count();
    let won = (0..N).filter(|&i| lw[i] && dtm_w[i] != UNK).count();
    let maxd = (0..N).filter(|&i| lw[i] && dtm_w[i] != UNK).map(|i| dtm_w[i]).max().unwrap();
    let atmax = (0..N).filter(|&i| lw[i] && dtm_w[i] == maxd).count();
    println!("  legal White-to-move positions: {legal}");
    println!("  won for White:                 {won}");
    println!("  max DTM: {maxd}   positions at max DTM: {atmax}");
    Table { pc, dtm_w, dtm_b }
}

// ---------------- chain ----------------
struct Chain {
    states: Vec<usize>,          // raw index of each chain state
    // per state: eligible moves; each either mate (None) or list of resulting White states (chain ids)
    moves: Vec<Vec<Option<Vec<u32>>>>,
    black_after: Vec<Vec<usize>>, // raw Black positions after each eligible move
}

fn longest_replies(t: &Table, b: usize) -> Vec<usize> {
    let (v, cap) = black_moves(t.pc, b);
    assert!(!cap);
    let d = t.dtm_b[b];
    let r: Vec<usize> = v.into_iter().filter(|&w| t.dtm_w[w] == d).collect();
    assert!(!r.is_empty());
    r
}

fn build_chain(t: &Table, start0: usize, canonical: bool) -> Chain {
    let key = |w: usize| if canonical { canon(w) } else { w };
    let start = key(start0);
    let mut id: FxMap<usize, u32> = FxMap::default();
    let mut states = vec![start];
    id.insert(start, 0);
    let mut moves = Vec::new();
    let mut black_after = Vec::new();
    let mut k = 0;
    while k < states.len() {
        let s = states[k];
        assert!(t.dtm_w[s] != UNK);
        let mut mv = Vec::new();
        let mut ba = Vec::new();
        for (b, _) in white_moves(t.pc, s) {
            if t.dtm_b[b] == UNK { continue; } // draw (stalemate / capture / drawing defence)
            ba.push(b);
            if t.dtm_b[b] == 0 { mv.push(None); continue; }
            let mut tg = Vec::new();
            for w in longest_replies(t, b) {
                let n = states.len() as u32;
                let w = key(w);
                let e = *id.entry(w).or_insert_with(|| { states.push(w); n });
                tg.push(e);
            }
            mv.push(Some(tg));
        }
        assert!(!mv.is_empty());
        moves.push(mv);
        black_after.push(ba);
        k += 1;
    }
    Chain { states, moves, black_after }
}

// ---------------- numeric types ----------------
trait Num: Copy + Add<Output = Self> + Mul<Output = Self> + Div<Output = Self> {
    fn from_u64(x: u64) -> Self;
    fn zero() -> Self { Self::from_u64(0) }
}
impl Num for f64 { fn from_u64(x: u64) -> Self { x as f64 } }

#[derive(Clone, Copy, Debug)]
struct DD { hi: f64, lo: f64 }
fn two_sum(a: f64, b: f64) -> (f64, f64) { let s = a + b; let bb = s - a; (s, (a - (s - bb)) + (b - bb)) }
fn quick_two_sum(a: f64, b: f64) -> (f64, f64) { let s = a + b; (s, b - (s - a)) }
impl Add for DD {
    type Output = DD;
    fn add(self, o: DD) -> DD {
        let (s, e) = two_sum(self.hi, o.hi);
        let (t, f) = two_sum(self.lo, o.lo);
        let (s, e) = quick_two_sum(s, e + t);
        let (hi, lo) = quick_two_sum(s, e + f);
        DD { hi, lo }
    }
}
impl Sub for DD { type Output = DD; fn sub(self, o: DD) -> DD { self + DD { hi: -o.hi, lo: -o.lo } } }
impl Mul for DD {
    type Output = DD;
    fn mul(self, o: DD) -> DD {
        let p = self.hi * o.hi;
        let e = self.hi.mul_add(o.hi, -p) + (self.hi * o.lo + self.lo * o.hi);
        let (hi, lo) = quick_two_sum(p, e);
        DD { hi, lo }
    }
}
impl Div for DD {
    type Output = DD;
    fn div(self, b: DD) -> DD {
        let q1 = self.hi / b.hi;
        let r = self - b * DD { hi: q1, lo: 0.0 };
        let q2 = r.hi / b.hi;
        let r = r - b * DD { hi: q2, lo: 0.0 };
        let q3 = r.hi / b.hi;
        let (a, c) = quick_two_sum(q1, q2);
        DD { hi: a, lo: c } + DD { hi: q3, lo: 0.0 }
    }
}
impl Num for DD { fn from_u64(x: u64) -> Self { let hi = x as f64; DD { hi, lo: (x as i128 - hi as i128) as f64 } } }

fn dd_to_string(x: DD, ndec: usize) -> String {
    let h = x.hi.floor();
    let mut ip = h as i128;
    let mut r = x - DD { hi: h, lo: 0.0 };
    while r.hi < 0.0 { ip -= 1; r = r + DD::from_u64(1); }
    while r.hi >= 1.0 { ip += 1; r = r - DD::from_u64(1); }
    let mut s = format!("{ip}.");
    for _ in 0..ndec {
        r = r * DD::from_u64(10);
        let mut d = r.hi.floor();
        let mut rr = r - DD { hi: d, lo: 0.0 };
        while rr.hi < 0.0 { d -= 1.0; rr = rr + DD::from_u64(1); }
        while rr.hi >= 1.0 { d += 1.0; rr = rr - DD::from_u64(1); }
        s.push((b'0' + d as u8) as char);
        r = rr;
    }
    s
}

include!("u256.rs");
include!("dense.rs");

// ---------------- Monte Carlo ----------------
fn monte_carlo(ch: &Chain, games: usize, threads: usize, seed: u64) -> (f64, f64) {
    // flatten
    let n = ch.states.len();
    let mut ms = vec![0u32; n + 1];
    let mut mrep_start: Vec<u32> = Vec::new(); // per move: start in reps; mate => u32::MAX
    let mut mrep_len: Vec<u8> = Vec::new();
    let mut reps: Vec<u32> = Vec::new();
    for s in 0..n {
        for m in &ch.moves[s] {
            match m {
                None => { mrep_start.push(u32::MAX); mrep_len.push(0); }
                Some(tg) => { mrep_start.push(reps.len() as u32); mrep_len.push(tg.len() as u8); reps.extend(tg); }
            }
        }
        ms[s + 1] = mrep_start.len() as u32;
    }
    let per = games / threads;
    let results: Vec<Vec<u64>> = std::thread::scope(|sc| {
        let hs: Vec<_> = (0..threads).map(|th| {
            let (ms, mrep_start, mrep_len, reps) = (&ms, &mrep_start, &mrep_len, &reps);
            sc.spawn(move || {
                let mut st = seed ^ (0x1234_5678_9abc_def1u64.wrapping_mul(th as u64 + 1));
                let mut next = || { st = st.wrapping_add(0x9E3779B97F4A7C15); let mut z = st;
                    z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9); z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB); z ^ (z >> 31) };
                let mut res = Vec::with_capacity(per);
                for _ in 0..per {
                    let mut s = 0usize; let mut t = 0u64;
                    loop {
                        t += 1;
                        let a = ms[s] as u64; let nm = ms[s + 1] as u64 - a;
                        let m = (a + ((next() as u128 * nm as u128) >> 64) as u64) as usize;
                        let rs = mrep_start[m];
                        if rs == u32::MAX { break; }
                        let r = ((next() as u128 * mrep_len[m] as u128) >> 64) as u32;
                        s = reps[(rs + r) as usize] as usize;
                    }
                    res.push(t);
                }
                res
            })
        }).collect();
        hs.into_iter().map(|h| h.join().unwrap()).collect()
    });
    let all: Vec<f64> = results.into_iter().flatten().map(|x| x as f64).collect();
    let m = all.iter().sum::<f64>() / all.len() as f64;
    let var = all.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / (all.len() as f64 - 1.0);
    (m, (var / all.len() as f64).sqrt())
}

fn agree_digits(a: &str, b: &str) -> usize {
    // count of matching significant digits (ignoring commas/points)
    let fa: Vec<char> = a.chars().filter(|c| c.is_ascii_digit()).collect();
    let fb: Vec<char> = b.chars().filter(|c| c.is_ascii_digit()).collect();
    fa.iter().zip(fb.iter()).take_while(|(x, y)| x == y).count()
}

fn run(label: &str, pc: Piece, wk: usize, p: usize, bk: usize, doc: &str, mc_games: usize) {
    println!("==================== {label} ====================");
    let t0 = Instant::now();
    let t = build_table(pc);
    println!("  table built in {:.1}s", t0.elapsed().as_secs_f64());
    let start = idx(wk, p, bk);
    assert!(legal_w(pc, start));
    println!("  start {}: DTM {}", label, t.dtm_w[start]);
    let wm = white_moves(pc, start);
    let mut elig = 0;
    println!("  first moves: legal {}", wm.len());
    for (b, nm) in &wm {
        let d = t.dtm_b[*b];
        let (_, cap) = black_moves(pc, *b);
        if d != UNK { elig += 1; }
        println!("    {nm:5} -> {}", if d == UNK { format!("draw{}", if cap { " (capture)" } else { "" }) } else { format!("mate in {} (counting first move)", d as u32 + 1) });
    }
    println!("  eligible first moves: {elig} / {}", wm.len());
    // all orientations of the start at max DTM?
    let t1 = Instant::now();
    let ch = build_chain(&t, start, false);
    let n = ch.states.len();
    println!("  raw reachable White positions: {n} (built {:.1}s)", t1.elapsed().as_secs_f64());
    // symmetry counts
    let mut wcls: FxSet<usize> = FxSet::default();
    let mut bcls: FxSet<usize> = FxSet::default();
    let mut braw: FxSet<usize> = FxSet::default();
    let mut wrep: FxMap<usize, usize> = FxMap::default(); // class -> chain state
    for (s, &raw) in ch.states.iter().enumerate() {
        let c = canon(raw);
        wcls.insert(c);
        wrep.entry(c).or_insert(s);
        for &b in &ch.black_after[s] { bcls.insert(canon(b)); braw.insert(b); }
    }
    println!("  reachable White classes (mod 8 symmetries): {}", wcls.len());
    println!("  reachable Black classes (incl. mates):      {}   (raw Black positions: {})", bcls.len(), braw.len());
    let mates_cls = bcls.iter().filter(|&&c| t.dtm_b[c] == 0).count();
    println!("    of which mates: {mates_cls}");
    // edge counts
    let we_moves: usize = wrep.values().map(|&s| ch.moves[s].len()).sum();
    let we_distinct: usize = wrep.values().map(|&s| { let st: FxSet<usize> = ch.black_after[s].iter().map(|&b| canon(b)).collect(); st.len() }).sum();
    let mut be_moves = 0usize; let mut be_distinct = 0usize; let mut be_all = 0usize;
    for &c in &bcls {
        if t.dtm_b[c] == 0 { continue; }
        let r = longest_replies(&t, c);
        be_moves += r.len();
        let st: FxSet<usize> = r.iter().map(|&w| canon(w)).collect();
        be_distinct += st.len();
        be_all += black_moves(pc, c).0.len();
    }
    println!("  White edges: sum of eligible moves over White classes = {we_moves}; distinct (W class, B class) pairs = {we_distinct}");
    println!("  Black edges: sum of longest replies over non-mate Black classes = {be_moves}; distinct (B class, W class) pairs = {be_distinct}; all legal replies = {be_all}");
    let raw_we: usize = ch.moves.iter().map(|m| m.len()).sum();
    println!("  raw chain: White move edges {raw_we}");
    let e_final = solve_and_certify(&t, &ch, start, doc);
    if mc_games > 0 {
        let t4 = Instant::now();
        let (m, se) = monte_carlo(&ch, mc_games, 8, 0xC0FFEE);
        println!("  Monte Carlo ({mc_games} games): mean {:.1}, s.e. {:.1}, z vs exact = {:.2} ({:.1}s)", m, se, (m - e_final) / se, t4.elapsed().as_secs_f64());
    }
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let which = args.get(1).map(|s| s.as_str()).unwrap_or("both");
    if which == "selftest" {
        let mut x: u64 = 88172645463325252;
        let mut rnd = || { x ^= x << 13; x ^= x >> 7; x ^= x << 17; x };
        for _ in 0..2000 {
            let a = ((rnd() as u128) << 40) ^ rnd() as u128; let b = (rnd() >> (rnd() % 60)) as u128 + 1; let k = rnd() >> 50;
            assert_eq!(rat_dec(a, b, 30), rat_dec256(U256::from_u128(a), U256::from_u128(b), 30));
            let p = U256::from_u128(a).mul_small(k); let (q, r) = p.divrem(U256::from_u128(b));
            { let e = (a as f64) * (k as f64) / b as f64; assert!((q.to_f64() - e).abs() <= e * 1e-14 + 1.0); assert!(r < U256::from_u128(b)); assert_eq!(q.mul_small(1).add(U256::zero()), q); }
            let f = (rnd() as f64) / 7.0e10; let s = f64_scaled128(f); let back = s.mag.to_f64() / 2f64.powi(128);
            assert!((back - f).abs() <= f * 1e-15);
            let big = U256::from_u128(a).mul_small(k).mul_small(rnd()).mul_small(1 + (rnd() >> 40));
            assert_eq!(big.dec().parse::<f64>().unwrap() / big.to_f64() , 1.0);
        }
        println!("selftest ok"); return;
    }
    let mc: usize = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(8000);
    if which == "KQK" || which == "both" {
        // White Ka1, Qb2; Black Kf5
        run("KQK", Piece::Queen, sq(0, 0), sq(1, 1), sq(5, 4), "714850.823417811795696553", mc);
    }
    if which == "KRK" || which == "both" {
        // White Kb1, Rc2; Black Kd3
        run("KRK", Piece::Rook, sq(1, 0), sq(2, 1), sq(3, 2), "27714941952.368893290257099826", 0);
    }
}
