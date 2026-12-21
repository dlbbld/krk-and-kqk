//! Central Pair with a direct corner finish. Coordinates in the finish
//! are relative to the player's current view of the board. The controller
//! never consults the graph checker, an engine or an endgame table.

use crate::position::{Position, Turn as Side, bishop_attacks, bit, king_attacks};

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
    Uncorner => "1.1", "Leave a corner";
    Walk => "1.2", "Approach the centre";
    Clear => "1.3", "Clear a square beside our king";
    Cover => "1.4", "Cover the square across the middle";
    Free => "1.5", "Move a bishop away";
    Place => "2.1", "Put a bishop in place";
    Prepare => "2.2", "Line up a bishop";
    Switch => "2.3", "Change sides";
    Reroute => "2.4", "Find another route";
    Corner => "3.1", "Change sides if Black is next to a1";
    Turn => "3.2", "Turn the pair";
    Straight => "3.3", "Open the diagonal";
    Lead => "4.1", "Step forward";
    Again => "4.2", "Step forward again";
    First => "4.3", "Advance the first bishop";
    Second => "4.4", "Advance the other bishop";
    Join => "4.5", "Rejoin the pair";
    Around => "5.1", "Walk behind the bishops";
    Lower => "5.2", "Clear the way";
    Raise => "5.3", "Raise the right bishop";
    Other => "5.4", "Move the left bishop";
    StepLeft => "5.5", "Step left";
    Return => "5.6", "Bring the bishops to the sixth rank";
    Mate => "5.7", "Mate on d5";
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
            Return => &["Three files to the right", "Two files to the right"],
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
    fn for_king(wk: u8) -> Self {
        let transpose = matches!(wk % 8, 3 | 4);
        let mut view = Self {
            origin: 0,
            transpose,
        };
        view.origin = wk ^ view.actual(square(b"c4"));
        debug_assert!(matches!(view.origin, 0 | 7 | 56 | 63));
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

fn walk(p: Position, q: Position) -> Option<(Rule, u8)> {
    let (from, to) = moved(p, q);
    // Higher tie-break scores win. Five is the maximum approach distance.
    if from == p.wk {
        return (approach(to) < approach(from)).then_some((Walk, 5 - approach(to)));
    }
    // Only an adjacent mirror image across d/e or 4/5 qualifies.
    let across = (bit(p.bk ^ 7) | bit(p.bk ^ 56)) & king_attacks(p.bk);
    let rule = if centre(from) == (3, 3) {
        Uncorner
    } else if distance(from, p.wk) == 1 {
        Clear
    } else if bishop_attacks(to, q.occupied()) & across != 0 {
        Cover
    } else {
        Free
    };
    Some((rule, files_ranks(to, p.bk)))
}

fn assemble(p: Position, q: Position, view: Frame) -> Option<(Rule, u8)> {
    let (from, to) = moved(p, q);
    if from == p.wk {
        return (view.local(to) == square(b"c5")).then_some((Switch, 0));
    }
    let targets = bit(view.actual(square(b"d4"))) | bit(view.actual(square(b"d5")));
    if bit(from) & targets != 0 {
        return None;
    }
    // Prefer the lowest destination rank across both bishops in this view.
    let low = 7 - view.local(to) / 8;
    Some(if bit(to) & targets != 0 {
        (Place, low)
    } else if bishop_attacks(to, q.occupied()) & targets != 0 {
        (Prepare, low)
    } else {
        (Reroute, low)
    })
}

/// First applicable rule, then all its ties. Safety is a stated test in
/// the two setup phases only. In the finish the script itself must work.
fn setup(p: Position, view: Option<Frame>) -> Vec<Choice> {
    let mut best = None;
    let mut result = Vec::new();
    for q in p.white_moves() {
        let Some((rule, score)) = (match view {
            None => walk(p, q),
            Some(v) => assemble(p, q, v),
        }) else {
            continue;
        };
        let key = (rule, std::cmp::Reverse(score));
        if best.is_some_and(|old| key > old)
            || q.can_capture()
            || q.stalemate()
            || (p.wk == q.wk && centre(moved(p, q).1) == (3, 3))
        {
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
    Align,
    Orient,
    Mirror,
    Push,
    LeadAgain,
    FirstBishop,
    SecondBishop,
    Regroup,
    Finish,
    Cross,
    CheckFile,
    RaiseRight,
    PlaceLeft,
    ShiftKing,
    Sixth,
    Last,
    End,
}

#[derive(Debug, Copy, Clone, Eq, PartialEq, Hash)]
enum Play {
    K(u8),
    B(u8),
}
use Play::*;

/// Only the final pair of moves onto the sixth rank has a fixed continuation.
/// During the advance each bishop responds to Black's latest square.
#[derive(Debug, Copy, Clone, Default, Eq, PartialEq, Hash)]
pub struct State {
    view: Frame,
    task: Task,
    pending: Option<(Rule, Play)>,
}

impl State {
    fn sequence(self, p: Position, rule: Rule, moves: &[Play], then: Task) -> Choice {
        assert_eq!(moves.len(), rule.steps().len().max(1));
        assert!(moves.len() <= 2);
        let next = Self {
            task: then,
            pending: moves.get(1).map(|&second| (rule, second)),
            ..self
        };
        self.play(p, rule, moves[0], next)
    }

    fn play(self, p: Position, rule: Rule, m: Play, next: State) -> Choice {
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
            step: rule.steps().len() - usize::from(next.pending.is_some()),
        }
    }
}

/// Return all permitted White choices. Call with a legal White position
/// and either the initial state or the state returned before Black's reply.
/// A drawn start has no method move.
pub fn choices(p: Position, mut state: State) -> Vec<Choice> {
    if state.task == Task::Setup {
        if approach(p.wk) != 0 {
            return setup(p, None);
        }
        let view = Frame::for_king(p.wk);
        if p.bishops() != (bit(view.actual(square(b"d4"))) | bit(view.actual(square(b"d5")))) {
            return setup(p, Some(view));
        }
        state.view = view;
        state.task = Task::Align;
    }
    vec![finish(p, state)]
}

fn finish(p: Position, mut state: State) -> Choice {
    use Task::*;
    if let Some((rule, second)) = state.pending.take() {
        return state.play(p, rule, second, state);
    }
    loop {
        let v = state.view;
        let w = v.local(p.wk);
        let k = v.local(p.bk);
        let file = k % 8;
        let rank = k / 8;
        // Between bishop steps the lower index belongs to the unplayed bishop.
        let left = v.local(p.dark).min(v.local(p.light));
        let x = left % 8;
        let y = left / 8;
        let seq = |rule, moves: &[Play], then| state.sequence(p, rule, moves, then);
        match state.task {
            Align => {
                if k == square(b"a2") || k == square(b"b1") {
                    // Play Kc5 in this view. The next view has that king on c4.
                    let mut c = seq(Corner, &[K(square(b"c5"))], Align);
                    c.next.view.reflect(56);
                    return c;
                }
                if file.min(7 - file) < rank.min(7 - rank) {
                    return seq(Turn, &[K(square(b"d3"))], Mirror);
                }
                return seq(Straight, &[B(square(b"e4"))], Orient);
            }
            Mirror => {
                state.view.transpose = !v.transpose;
                state.task = Orient;
            }
            Orient => {
                state.view.reflect(7);
                if rank < 3 {
                    state.view.reflect(56);
                }
                state.task = Push;
            }
            Push => {
                if file <= x + 1 && distance(k, w + 8) > 1 {
                    return seq(Lead, &[K(w + 8)], LeadAgain);
                }
                state.task = FirstBishop;
            }
            LeadAgain => {
                if rank == w / 8 + 1 {
                    return seq(Again, &[K(w + 8)], FirstBishop);
                }
                state.task = FirstBishop;
            }
            FirstBishop | SecondBishop => {
                let first = state.task == FirstBishop;
                let b = if first && file > x + 1 {
                    left + 1
                } else {
                    left
                };
                let dest = if file > b % 8 && p.occupied() & bit(v.actual(b + 9)) == 0 {
                    b + 9
                } else {
                    b + 7
                };
                if first {
                    return seq(First, &[B(dest)], SecondBishop);
                }
                return seq(Second, &[B(dest)], Regroup);
            }
            Regroup => {
                assert_eq!(v.local(p.dark).max(v.local(p.light)), left + 1);
                assert!(matches!(y, 4 | 5));
                state.task = if y == 4 { Push } else { Finish };
                if w != left + 2 {
                    return state.sequence(p, Join, &[K(left + 2)], state.task);
                }
            }
            Finish => {
                assert_eq!(w, left + 2);
                if x >= 3 {
                    // For a central pair we choose the corner on our king's side.
                    state.view.reflect(7);
                    state.task = CheckFile;
                } else {
                    state.task = Cross;
                }
            }
            Cross => {
                // From the right end, pass behind both bishops on rank five.
                if w % 8 > x {
                    return seq(Around, &[K(32 + w % 8 - 1)], Cross);
                }
                return seq(Around, &[K(left - 1)], CheckFile);
            }
            CheckFile => {
                assert_eq!(w + 1, left);
                assert!(matches!(w, 40..=42));
                if file == x + 1 {
                    return seq(Lower, &[B(left - 9)], RaiseRight);
                }
                state.task = RaiseRight;
            }
            RaiseRight => {
                return seq(Raise, &[B(w + 11)], PlaceLeft);
            }
            PlaceLeft => {
                // The lower bishop is the one that has yet to take its turn.
                if w == square(b"a6") {
                    return seq(Other, &[B(left - 7)], Sixth);
                }
                return seq(Other, &[B(w + 10)], ShiftKing);
            }
            ShiftKing => return seq(StepLeft, &[K(w - 1)], Sixth),
            Sixth => {
                let then = if w == square(b"a6") { End } else { Last };
                return seq(Return, &[B(w + 3), B(w + 2)], then);
            }
            Last => return seq(Mate, &[B(square(b"d5"))], End),
            End | Setup => unreachable!("unexpected continuation {state:?}"),
        }
    }
}
