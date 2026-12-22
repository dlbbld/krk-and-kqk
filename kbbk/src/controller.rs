//! Central Pair with twelve-, six- and two-square cages. Coordinates in the finish
//! are relative to the player's current view of the board. The controller
//! never consults the graph checker, an engine or an endgame table.

use crate::position::{Position, Turn as Side, bishop_attacks, bit};

macro_rules! rules {
    ($($id:ident => $number:literal, $name:literal;)*) => {
        #[derive(Debug, Copy, Clone, Eq, PartialEq, Hash, Ord, PartialOrd)]
        pub enum Rule { $($id,)* }
        impl Rule {
            pub const ALL: &[Self] = &[$(Self::$id,)*];
            pub fn number(self) -> &'static str { match self { $(Self::$id => $number,)* } }
            pub fn name(self) -> &'static str { match self { $(Self::$id => $name,)* } }
        }
    };
}

rules! {
    Ba3 => "0.1", "Play Ba3";
    ClearB3 => "0.2", "Clear b3 with Be4";
    Northwest => "0.3", "Step towards a8";
    Kb3 => "0.4", "Play Kb3";
    FirstCheck => "0.5", "Give the first check";
    SecondCheck => "0.6", "Give the second check";
    Mate => "1.1", "Mate at once";
    CloseNow => "1.1a", "Complete the six-square cage";
    CloseNext => "1.1b", "Prepare the six-square cage";
    TurnPair => "1.1c", "Turn the central pair";
    Clear => "1.2", "Clear a long diagonal";
    Place => "1.3", "Occupy the centre";
    Enter => "1.4", "Take a long diagonal";
    Save => "1.5", "Move the bishop next to Black";
    Prepare => "1.6", "Line up a bishop";
    CentralCheck => "1.7", "Check from the centre";
    CornerEntry => "1.7a", "Play Bc5 or Bd6";
    Walk => "1.8", "Approach the centre";
    Switch => "1.9", "Change squares beside the centre";
    Reroute => "1.10", "Find another route";
    Approach => "2.1", "Approach c5 or f5";
    Forward => "2.2", "Step to f6";
    Wide => "2.3", "Step to g5";
    Shift => "2.4", "Shift to c5 and d5";
    Cross => "2.5", "Cross to d5 and e5";
    KingWait => "3.1", "Wait beside the pair";
    Lead => "3.2", "Take the lead";
    Extra => "3.3", "Step to the seventh rank";
    Lift => "3.4", "Shift to the sixth rank";
    Escape => "4.1", "Follow Black to g6";
    RightMate => "4.2", "Mate on h8";
    Around => "4.3", "Walk behind the bishops";
    Tempo => "4.4", "Wait on the fifth rank";
    Turn => "4.5", "Step alongside the pair";
    LeftMate => "4.6", "Mate from a6";
    OffsetMate => "4.7", "Mate from b6";
}
use Rule::*;

#[derive(Debug, Copy, Clone)]
pub struct Choice {
    pub after: Position,
    pub rule: Rule,
    pub next: State,
    step: usize,
}

impl Rule {
    pub fn steps(self) -> &'static [&'static str] {
        match self {
            Shift => &["Move to c5", "Move to d5"],
            Cross => &[
                "Cross with the first bishop",
                "Complete the central pair on rank five",
            ],
            Lift => &["Raise the first bishop", "Complete the pair on rank six"],
            RightMate => &["Move to c5", "Check on d5", "Mate on d4"],
            LeftMate => &[
                "Cover c8 from d7",
                "Wait on c5",
                "Check on d6",
                "Mate on c6",
            ],
            OffsetMate => &[
                "Move to e7",
                "Move to d7",
                "Move to a6",
                "Check on d6",
                "Mate on c6",
            ],
            _ => &[],
        }
    }
}

impl Choice {
    pub fn label(self) -> (String, &'static str) {
        if self.step == 0 {
            (self.rule.number().into(), self.rule.name())
        } else {
            (
                format!("{}({})", self.rule.number(), self.step),
                self.rule.steps()[self.step - 1],
            )
        }
    }
}

#[inline]
fn distance(a: u8, b: u8) -> u8 {
    (a % 8).abs_diff(b % 8).max((a / 8).abs_diff(b / 8))
}

const fn square(name: &[u8; 2]) -> u8 {
    (name[1] - b'1') * 8 + name[0] - b'a'
}

// Eight views. Convert a square on the turned board to the actual square.
#[derive(Debug, Copy, Clone, Default, Eq, PartialEq, Hash)]
struct Frame {
    origin: u8,
    transpose: bool,
}

fn swap(s: u8) -> u8 {
    s % 8 * 8 + s / 8
}

impl Frame {
    fn actual(self, s: u8) -> u8 {
        self.origin ^ if self.transpose { swap(s) } else { s }
    }
    fn local(self, s: u8) -> u8 {
        let t = self.origin ^ s;
        if self.transpose { swap(t) } else { t }
    }
    fn reflect(&mut self, mask: u8) {
        self.origin = self.actual(mask);
    }
    /// Put the pair on d4/e4 or d5/e5, Black above and our king on the right.
    fn for_cage(p: Position) -> Self {
        let mut view = Self {
            origin: 0,
            transpose: p.dark % 8 == p.light % 8,
        };
        if view.local(p.bk) / 8 < 4 {
            view.reflect(56);
        }
        if view.local(p.wk) % 8 < 4 {
            view.reflect(7);
        }
        view
    }
}

fn files_ranks(a: u8, b: u8) -> u8 {
    (a % 8).abs_diff(b % 8) + (a / 8).abs_diff(b / 8)
}
fn centre(s: u8) -> (u8, u8) {
    let x = (s % 8).min(7 - s % 8);
    let y = (s / 8).min(7 - s / 8);
    (3 - x, 3 - y)
}

/// Minimum files plus ranks to the eight squares bordering the central
/// four along a file or rank. From the central four it takes one step out.
fn approach(s: u8) -> u8 {
    let (x, y) = centre(s);
    (x + y).abs_diff(1)
}

pub fn moved(before: Position, after: Position) -> (u8, u8) {
    if before.wk != after.wk {
        (before.wk, after.wk)
    } else if before.dark != after.dark {
        (before.dark, after.dark)
    } else {
        (before.light, after.light)
    }
}

// Each bishop belongs to one of these two corner-to-corner diagonals.
const LONG: u64 = 0x8142_2418_1824_4281;

fn on_long(s: u8) -> bool {
    LONG & bit(s) != 0
}

/// The far side of the central four as seen from Black's triangle.
/// There is no triangle while Black is on a long diagonal.
fn targets(bk: u8) -> u64 {
    let (x, y) = (bk % 8, bk / 8);
    if x == y || x + y == 7 {
        0
    } else if x < y && x + y > 7 {
        bit(square(b"d4")) | bit(square(b"e4"))
    } else if x > y && x + y < 7 {
        bit(square(b"d5")) | bit(square(b"e5"))
    } else if x < y {
        bit(square(b"e4")) | bit(square(b"e5"))
    } else {
        bit(square(b"d4")) | bit(square(b"d5"))
    }
}

/// With Black above, only d7, e7 and c8-f8 fit the closer pair.
/// In any view these squares are at least two files or ranks beyond
/// the long diagonal. A half-turn exchanges the two central pairs.
fn near_targets(bk: u8) -> u64 {
    let (x, y) = centre(bk);
    if x.abs_diff(y) >= 2 {
        targets(bk ^ 63)
    } else {
        0
    }
}

fn in_six(p: Position) -> bool {
    p.bishops() == near_targets(p.bk)
}

/// After the first bishop lands, every reply must stay in the same six
/// and leave the other bishop a safe move to the missing central square.
fn can_complete(p: Position, pair: u64) -> bool {
    near_targets(p.bk) == pair
        && p.white_moves().any(|q| {
            q.wk == p.wk
                && q.bishops() == pair
                && !q.can_capture()
                && !q.stalemate()
                && !q.mate()
                && q.black_moves().all(in_six)
        })
}

// Reflect files and ranks as needed to put Black on e4. The other
// possible view interchanges c5 and d6, so the same move qualifies.
fn corner_entry(p: Position, to: u8) -> bool {
    if centre(p.wk) != (3, 3) || centre(p.bk) != (0, 0) {
        return false;
    }
    let target = to ^ (p.bk ^ square(b"e4"));
    target == square(b"c5") || target == square(b"d6")
}

/// Lower rule number wins, then higher preference and destination scores.
/// Only moves that avoid stalemate and immediate capture reach this function.
fn priority(p: Position, q: Position) -> Option<(Rule, u8, u8)> {
    if q.mate() {
        return Some((Mate, 0, 0));
    }
    let (from, to) = moved(p, q);
    let both = p.bishops() & !LONG == 0;
    if from == p.wk {
        if on_long(to) {
            return None;
        }
        let left = approach(to);
        // A king in a corner cannot stand between a bishop and the centre.
        let rule = if on_long(from) && centre(from) != (3, 3) {
            Clear
        } else if both {
            return None;
        } else if left < approach(from) {
            Walk
        } else if left == 0 && approach(from) == 0 && files_ranks(from, to) == 1 {
            Switch
        } else {
            return None;
        };
        return Some((rule, 0, 5 - left));
    }

    let near = near_targets(p.bk);
    if bit(to) & near != 0 {
        if q.bishops() == near {
            if q.black_moves().all(in_six) {
                return Some((CloseNow, 0, 0));
            }
        } else if q.black_moves().all(|r| can_complete(r, near)) {
            return Some((CloseNext, 0, 0));
        }
    }

    // With both bishops central, finish the far pair before clearing
    // a diagonal with the king. The nearer cage has priority above.
    if centre(p.dark) == (0, 0) && centre(p.light) == (0, 0) && targets(p.bk) == q.bishops() {
        return Some((TurnPair, 0, 0));
    }
    let far = files_ranks(to, p.bk);
    if both && targets(p.bk) & bit(to) != 0 {
        return Some((Place, 0, 0));
    }
    if on_long(from) {
        if distance(from, p.bk) == 1 {
            return Some((Save, u8::from(on_long(to)), far));
        }
        return (both && centre(to) == (0, 0) && q.check()).then_some((CentralCheck, 0, 0));
    }
    if on_long(to) {
        return Some((Enter, 0, 0));
    }

    // Off its long diagonal a bishop sees at most one entry square.
    // Test that square for access, but compare the bishop landings by distance.
    let entry = bishop_attacks(to, q.occupied()) & LONG & !q.occupied();
    if entry != 0 {
        let point = entry.trailing_zeros() as u8;
        let central = centre(point) == (0, 0);
        let steps = distance(p.bk, point);
        let can_aim = if central {
            let other_aligned = p.bishops() & LONG != 0;
            steps >= 2 || (other_aligned && centre(p.bk) == (0, 0))
        } else {
            steps >= 3
        };
        if can_aim {
            // Until a bishop reaches the centre, prefer entries Black cannot
            // guard in one step. Within each group prefer a central entry.
            let neither_central = centre(p.dark) != (0, 0) && centre(p.light) != (0, 0);
            let preference = 2 * u8::from(neither_central && steps >= 3) + u8::from(central);
            return Some((Prepare, preference, far));
        }
    }
    if corner_entry(p, to) {
        return Some((CornerEntry, 0, 0));
    }
    let (x, y) = centre(to);
    Some((Reroute, 0, 6 - x - y))
}

/// Until the first shift all decisions are made from the current board.
/// During the walk the bishops stay put, so a reply outside this triangle
/// is exactly a reply for which the existing pair no longer fits.
fn select(p: Position, cage: Option<Frame>) -> Vec<Choice> {
    let mut best = None;
    let mut result = Vec::new();
    for q in p.white_moves() {
        let (rule, preference, score) = if let Some(v) = cage {
            let inside = if in_six(p) { near_targets } else { targets };
            if q.wk == p.wk || q.stalemate() || q.black_moves().any(|r| inside(r.bk) != p.bishops())
            {
                continue;
            }
            let s = v.local(q.wk);
            let d = files_ranks(s, square(b"c5")).min(files_ranks(s, square(b"f5")));
            (Approach, 0, 14 - d)
        } else {
            if q.can_capture() || q.stalemate() {
                continue;
            }
            let Some(key) = priority(p, q) else { continue };
            key
        };
        let key = (rule, std::cmp::Reverse((preference, score)));
        if best.is_some_and(|old| key > old) {
            continue;
        }
        if best != Some(key) {
            best = Some(key);
            result.clear();
        }
        result.push(Choice {
            after: q,
            rule,
            next: State::default(),
            step: 0,
        });
    }
    result
}

#[derive(Debug, Copy, Clone, Default, Eq, PartialEq, Hash)]
enum Task {
    #[default]
    Setup,
    Corner(CornerStep),
    Twelve,
    Six,
    Raise,
    Exit,
    Across,
    Left,
    End,
}

#[derive(Debug, Copy, Clone, Eq, PartialEq, Hash)]
enum CornerStep {
    Bishop(u8),
    King,
    Check,
    Mate,
}

#[derive(Debug, Copy, Clone, Eq, PartialEq, Hash)]
enum Play {
    K(u8),
    B(u8),
}
use Play::*;

// A fixed sequence still returns just one White move at a time. Black gets
// every legal reply before the next call, including between bishop moves.
#[derive(Debug, Copy, Clone, Default, Eq, PartialEq, Hash)]
pub struct State {
    view: Frame,
    task: Task,
    pending: Option<(Rule, &'static [Play])>,
}

impl State {
    fn sequence(self, p: Position, rule: Rule, moves: &'static [Play], then: Task) -> Choice {
        let (&first, rest) = moves.split_first().unwrap();
        let step = rule.steps().len() - rest.len();
        let pending = (!rest.is_empty()).then_some((rule, rest));
        let next = Self {
            task: then,
            pending,
            ..self
        };
        self.play(p, rule, first, next, step)
    }

    fn king(self, p: Position, rule: Rule, to: u8, then: Task) -> Choice {
        self.play(p, rule, K(to), Self { task: then, ..self }, 0)
    }

    fn play(self, p: Position, rule: Rule, m: Play, next: State, step: usize) -> Choice {
        let (king, s) = match m {
            K(s) => (true, s),
            B(s) => (false, s),
        };
        let to = self.view.actual(s);
        let after = p
            .white_moves()
            .find(|&q| (p.wk != q.wk) == king && moved(p, q).1 == to)
            .unwrap_or_else(|| panic!("illegal {rule:?} {m:?} in {} {self:?}", p.fen(Side::White)));
        Choice {
            after,
            rule,
            next,
            step,
        }
    }
}

/// Orient the threatened bishop on b2 and Black on a2. In this picture
/// Black could only have arrived from a1 or b1, both of which offered
/// ...Kxb2. No safe setup move can lead here, so only a start can match.
fn phase_zero(p: Position) -> Option<Choice> {
    let origin = (if p.bk % 8 >= 4 { 7 } else { 0 }) | (if p.bk / 8 >= 4 { 56 } else { 0 });
    let view = Frame {
        origin,
        transpose: p.bk ^ origin == square(b"b1"),
    };
    if view.local(p.bk) != square(b"a2")
        || ![square(b"a4"), square(b"b4")].contains(&view.local(p.wk))
    {
        return None;
    }
    let b2 = bit(view.actual(square(b"b2")));
    if p.bishops() & b2 == 0 {
        return None;
    }
    let other = view.local((p.bishops() & !b2).trailing_zeros() as u8);
    if ![b"c2", b"d3", b"e4", b"f5", b"g6", b"h7"]
        .map(square)
        .contains(&other)
    {
        return None;
    }
    let state = State {
        view,
        ..State::default()
    };
    let next = State {
        task: Task::Corner(CornerStep::Bishop(other)),
        ..state
    };
    Some(state.play(p, Ba3, B(square(b"a3")), next, 0))
}

fn finish_corner(p: Position, state: State, step: CornerStep) -> Choice {
    use Task::Corner;
    match step {
        CornerStep::Bishop(from) => {
            // From c2 the diagonal step would occupy b3, our king's square.
            let (rule, to, then) = if from == square(b"c2") {
                (ClearB3, square(b"e4"), CornerStep::Bishop(square(b"e4")))
            } else {
                (Northwest, from + 7, CornerStep::King)
            };
            state.play(
                p,
                rule,
                B(to),
                State {
                    task: Corner(then),
                    ..state
                },
                0,
            )
        }
        CornerStep::King => state.king(p, Kb3, square(b"b3"), Corner(CornerStep::Check)),
        CornerStep::Check | CornerStep::Mate => {
            // The two replies to Bd5+ in the c2 line reverse the checks.
            let (rule, task) = if step == CornerStep::Check {
                (FirstCheck, Corner(CornerStep::Mate))
            } else {
                (SecondCheck, Task::End)
            };
            let mut checks = p.white_moves().filter(|q| q.check());
            let after = checks.next().expect("phase zero requires a check");
            assert!(checks.next().is_none(), "ambiguous phase-zero check");
            Choice {
                after,
                rule,
                next: State { task, ..state },
                step: 0,
            }
        }
    }
}

/// Return all permitted White choices. Carry the state across the Black
/// reply. Starting over in the middle of a line would lose its board view.
pub fn choices(p: Position, mut state: State) -> Vec<Choice> {
    if let Task::Corner(step) = state.task {
        return vec![finish_corner(p, state, step)];
    }
    if state.task == Task::Setup {
        if let Some(first) = phase_zero(p) {
            return vec![first];
        }
        let six = in_six(p);
        if !six && p.bishops() != targets(p.bk) {
            return select(p, None);
        }
        let v = Frame::for_cage(p);
        let w = v.local(p.wk);
        let wide = w == square(b"g5") && v.local(p.bk) % 8 >= 5;
        if w != square(b"f5") && !wide {
            return select(p, Some(v));
        }
        state.view = v;
        state.task = if six { Task::Six } else { Task::Twelve };
    }
    vec![finish(p, state)]
}

fn finish(p: Position, mut state: State) -> Choice {
    use Task::*;
    if let Some((rule, moves)) = state.pending.take() {
        return state.sequence(p, rule, moves, state.task);
    }
    let v = state.view;
    let w = v.local(p.wk);
    let k = v.local(p.bk);
    // Between fixed sequences the two bishops are adjacent on a rank.
    let left = v.local(p.dark).min(v.local(p.light));
    debug_assert_eq!(v.local(p.dark).max(v.local(p.light)), left + 1);
    let king = |rule, to, then| state.king(p, rule, to, then);
    let seq = |rule, moves, then| state.sequence(p, rule, moves, then);
    match state.task {
        Twelve => {
            if w == square(b"f5") && k == square(b"d6") {
                return king(Forward, square(b"f6"), Twelve);
            }
            if w == square(b"f5") && k == square(b"g8") {
                return king(Wide, square(b"g5"), Twelve);
            }
            // After Kf6 only c7/d7 are possible. After Kg5 against
            // Kg8 only f7/f8 are possible. The same file rule applies.
            const CD: &[Play] = &[B(square(b"c5")), B(square(b"d5"))];
            const DE: &[Play] = &[B(square(b"d5")), B(square(b"e5"))];
            const ED: &[Play] = &[B(square(b"e5")), B(square(b"d5"))];
            match k % 8 {
                1..=3 => seq(Shift, CD, Six),
                5 => seq(Cross, DE, Six),
                4 | 6 => seq(Cross, ED, Six),
                _ => unreachable!("outside the twelve"),
            }
        }
        Six => {
            // c5/d5 aims at e6. For d5/e5 shift all squares one file.
            if k == left + 17 {
                let wait = if w == left + 2 { left + 3 } else { left + 2 };
                return king(KingWait, wait, Six);
            }
            king(Lead, left + 10, Raise)
        }
        Raise => {
            if k == left + 16 {
                return king(Extra, left + 18, Raise);
            }
            const BC: &[Play] = &[B(square(b"b6")), B(square(b"c6"))];
            const CB: &[Play] = &[B(square(b"c6")), B(square(b"b6"))];
            const CD: &[Play] = &[B(square(b"c6")), B(square(b"d6"))];
            const DC: &[Play] = &[B(square(b"d6")), B(square(b"c6"))];
            let moves = match (left == square(b"c5"), k == left + 26) {
                (true, false) => BC,
                (true, true) => CB,
                (false, false) => CD,
                (false, true) => DC,
            };
            seq(Lift, moves, Exit)
        }
        Exit => {
            // Black escaped to the right or is alternating above the pair.
            if k % 8 > left % 8 + 1 {
                if w != square(b"g6") {
                    return king(Escape, w + 1, Exit);
                }
                const RIGHT: &[Play] = &[B(square(b"c5")), B(square(b"d5")), B(square(b"d4"))];
                return seq(RightMate, RIGHT, End);
            }
            king(Around, left + 2, Across)
        }
        Across => {
            if w % 8 > left % 8 {
                return king(Around, 32 + w % 8 - 1, Across);
            }
            if w == left - 8 && k == left + 16 {
                return king(Tempo, left - 9, Across);
            }
            king(Turn, left - 1, Left)
        }
        Left => {
            const FROM_A: &[Play] = &[
                B(square(b"d7")),
                B(square(b"c5")),
                B(square(b"d6")),
                B(square(b"c6")),
            ];
            const FROM_B: &[Play] = &[
                B(square(b"e7")),
                B(square(b"d7")),
                K(square(b"a6")),
                B(square(b"d6")),
                B(square(b"c6")),
            ];
            if w == square(b"a6") {
                seq(LeftMate, FROM_A, End)
            } else {
                seq(OffsetMate, FROM_B, End)
            }
        }
        End | Setup | Corner(_) => unreachable!("unexpected continuation {state:?}"),
    }
}
