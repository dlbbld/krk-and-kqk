//! The central pair development method. Nothing here consults the graph
//! checker, an engine or an endgame table. Coordinates in the finish are
//! relative to the player's current view of the board.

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
    Walk => "1.1", "Approach the centre";
    Clear => "1.2", "Clear a square beside a king";
    Cover => "1.3", "Cover the square across the middle";
    Inside => "1.4", "Bring a bishop inside";
    Free => "1.5", "Move a bishop away";
    Place => "2.1", "Put a bishop in place";
    Escape => "2.2", "Move an attacked bishop away";
    Prepare => "2.3", "Line up a bishop";
    Switch => "2.4", "Change sides";
    Reroute => "2.5", "Find another route";
    Corner => "3.1", "Black on a2";
    Beside => "3.2", "Black on b1";
    Turn => "3.3", "Turn the pair";
    Straight => "3.4", "Open the diagonal";
    Shift => "4.1", "Shift towards Black";
    Lead => "4.2", "Lead with the king";
    Wait => "4.3", "Wait with the right bishop";
    Raise => "4.4", "Advance the pair";
    Join => "4.5", "Rejoin the pair";
    Slide => "5.1", "Slide left";
    Approach => "5.2", "Walk to b5";
    Tempo => "5.3", "Wait on a5";
    Mate => "5.4", "Mate in the corner";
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
            Corner => &[
                "King to b4",
                "King to a4",
                "Bishop to e4",
                "Back to b4",
                "King to c4",
            ],
            Beside => &["King to b4", "Bishop to e4", "King to c4"],
            Shift => &["Outside bishop", "Second bishop"],
            Raise => &["First destination", "Second destination"],
            Slide => &[
                "Bishop down and right",
                "King one file left",
                "Bishop down and left",
                "Bishop two squares up and left",
            ],
            Approach => &["King to c5", "King to b5"],
            Mate => &[
                "King to a6",
                "Bishop to d7",
                "Bishop to c5",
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
    let (x, y) = centre(to);
    let rule = if distance(from, p.wk) == 1 || distance(from, p.bk) == 1 {
        Clear
    } else if bishop_attacks(to, q.occupied()) & across != 0 {
        Cover
    } else if x <= 1 && y <= 1 {
        Inside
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
    let far = files_ranks(to, p.bk);
    Some(if bit(to) & targets != 0 {
        (Place, 0)
    } else if distance(from, p.bk) == 1 {
        (Escape, far)
    } else if bishop_attacks(to, q.occupied()) & targets != 0 {
        (Prepare, 0)
    } else {
        (Reroute, far)
    })
}

/// First applicable rule, then all its ties. Safety is a stated test in
/// the two setup phases only. In the finish the script itself must work.
fn setup(p: Position, view: Option<Frame>) -> Vec<Choice> {
    let mut best = None;
    let mut result = Vec::new();
    for q in p.white_moves() {
        let Some((rule, far)) = (match view {
            None => walk(p, q),
            Some(v) => assemble(p, q, v),
        }) else {
            continue;
        };
        let key = (rule, std::cmp::Reverse(far));
        if best.is_some_and(|old| key > old) || q.can_capture() || q.stalemate() || q.trap() {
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
    TestWait(u8),
    Advance(u8),
    Reflect,
    Regroup,
    Finish,
    TestTempo,
    Deliver,
    End,
}

#[derive(Debug, Copy, Clone, Eq, PartialEq, Hash)]
enum Play {
    K(u8),
    B(u8),
}
use Play::*;

/// A fixed continuation contains at most four further White moves. A new
/// game starts with no continuation. Black never cancels a pending move.
#[derive(Debug, Copy, Clone, Default, Eq, PartialEq, Hash)]
pub struct State {
    view: Frame,
    task: Task,
    pending: Option<(Rule, [Option<Play>; 4])>,
}

impl State {
    fn sequence(self, p: Position, rule: Rule, moves: &[Play], then: Task) -> Choice {
        let mut next = Self {
            task: then,
            pending: None,
            ..self
        };
        assert_eq!(moves.len(), rule.steps().len().max(1));
        if moves.len() > 1 {
            assert!(moves.len() <= 5);
            next.pending = Some((rule, std::array::from_fn(|i| moves.get(i + 1).copied())));
        }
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
        let remaining = next.pending.map_or(0, |(_, q)| q.iter().flatten().count());
        Choice {
            after,
            rule,
            next,
            step: rule.steps().len() - remaining,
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
    if let Some((rule, [Some(first), a, b, c])) = state.pending {
        let mut next = state;
        next.pending = a.map(|_| (rule, [a, b, c, None]));
        return state.play(p, rule, first, next);
    }
    loop {
        let v = state.view;
        let w = v.local(p.wk);
        let k = v.local(p.bk);
        let file = k % 8;
        let rank = k / 8;
        // The left bishop fixes the moving reference point for a pair.
        // Keep it explicitly through a waiting move that breaks the pair.
        let left = v.local(p.dark).min(v.local(p.light));
        let x = left % 8;
        let y = left / 8;
        let seq = |rule, moves: &[Play], then| state.sequence(p, rule, moves, then);
        match state.task {
            Align => {
                let corner = [
                    K(square(b"b4")),
                    K(square(b"a4")),
                    B(square(b"e4")),
                    K(square(b"b4")),
                    K(square(b"c4")),
                ];
                if k == square(b"a2") {
                    return seq(Corner, &corner, Orient);
                }
                if k == square(b"b1") {
                    return seq(
                        Beside,
                        &[K(square(b"b4")), B(square(b"e4")), K(square(b"c4"))],
                        Orient,
                    );
                }
                // Black is nearer a side file than either end rank.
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
                // In this view the pair advances up the board. The next
                // rank starts eight squares above the present one.
                if file < x {
                    return seq(Shift, &[B(left + 7), B(left + 8)], Regroup);
                }
                if file > x + 1 {
                    return seq(Shift, &[B(left + 10), B(left + 9)], Reflect);
                }
                if distance(k, left + 10) == 1 {
                    return seq(Lead, &[K(left + 11)], Push);
                }
                return seq(Lead, &[K(left + 10)], TestWait(left));
            }
            TestWait(base) => {
                if k == base + 16 {
                    return seq(Wait, &[B(base - 6)], Advance(base));
                }
                state.task = Advance(base);
            }
            Advance(base) => {
                let moves = if file <= base % 8 {
                    [B(base + 7), B(base + 8)]
                } else if file == base % 8 + 1 {
                    [B(base + 9), B(base + 8)]
                } else {
                    [B(base + 8), B(base + 9)]
                };
                return seq(Raise, &moves, Regroup);
            }
            Reflect => {
                state.view.reflect(7);
                state.task = Regroup;
            }
            Regroup => {
                if w % 8 < x + 1 {
                    return seq(Join, &[K((y - 1) * 8 + w % 8 + 1)], Regroup);
                }
                if w != left + 2 {
                    return seq(Join, &[K(left + 2)], Regroup);
                }
                state.task = if y == 4 { Push } else { Finish };
            }
            Finish => {
                if x > 1 {
                    // For Bd6 Be6 Kf6 this is Bf5 Ke6 Be4 Bc6.
                    return seq(
                        Slide,
                        &[B(left - 6), K(left + 1), B(left - 15), B(left - 1)],
                        Finish,
                    );
                }
                return seq(Approach, &[K(square(b"c5")), K(square(b"b5"))], TestTempo);
            }
            TestTempo => {
                if k == square(b"b8") {
                    return seq(Tempo, &[K(square(b"a5"))], Deliver);
                }
                state.task = Deliver;
            }
            Deliver => {
                return seq(
                    Mate,
                    &[
                        K(square(b"a6")),
                        B(square(b"d7")),
                        B(square(b"c5")),
                        B(square(b"d6")),
                        B(square(b"c6")),
                    ],
                    End,
                );
            }
            End | Setup => unreachable!("unexpected continuation {state:?}"),
        }
    }
}
