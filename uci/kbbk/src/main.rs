//! Training adapter for the standalone KBBK development controller.
//! Normalise to White owning the bishops. Retain the controller's state
//! throughout a position's move list, including a player's choice of ties.

use kbbk::controller::{State, choices, moved};
use kbbk::position::{Position, Turn, bit};
use std::collections::HashMap;
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy)]
struct Game {
    board: Position,
    turn: Turn,
    state: State,
    flip: u8,
    restarted: bool,
}

type Move = (u8, u8);
const DRAW: u8 = u8::MAX;

impl Game {
    fn notation(&self, (from, to): Move) -> String {
        let [a, b] = [from ^ self.flip, to ^ self.flip];
        format!(
            "{}{}{}{}",
            char::from(b'a' + a % 8),
            a / 8 + 1,
            char::from(b'a' + b % 8),
            b / 8 + 1
        )
    }

    fn read(args: &[&str]) -> Option<Self> {
        let ["fen", board, turn, rights, ep, half, full, tail @ ..] = args else {
            return None;
        };
        let mut fen = args[1..7].join(" ");
        let flip = if board.contains('b') {
            let rows = board.split('/').rev().collect::<Vec<_>>().join("/");
            let swapped: String = rows
                .chars()
                .map(|c| {
                    if c.is_ascii_uppercase() {
                        c.to_ascii_lowercase()
                    } else {
                        c.to_ascii_uppercase()
                    }
                })
                .collect();
            let side = match *turn {
                "w" => "b",
                "b" => "w",
                _ => return None,
            };
            fen = format!("{swapped} {side} {rights} {ep} {half} {full}");
            56
        } else {
            0
        };
        let (board, turn) = Position::parse(&fen)?;
        let mut game = Self {
            board,
            turn,
            state: State::default(),
            flip,
            restarted: false,
        };
        if !tail.is_empty() {
            let moves = tail.strip_prefix(&["moves"])?;
            for token in moves {
                game.apply(token)?;
            }
        }
        Some(game)
    }

    fn apply(&mut self, token: &str) -> Option<()> {
        let p = self.board;
        match self.turn {
            Turn::White => {
                self.board = p
                    .white_moves()
                    .find(|&q| self.notation(moved(p, q)) == token)?;
                if let Some(c) = choices(p, self.state)
                    .into_iter()
                    .find(|c| c.after == self.board)
                {
                    self.state = c.next;
                } else {
                    self.restarted = true;
                    self.state = State::default();
                }
                self.turn = Turn::Black;
            }
            Turn::Black => {
                // A bishop capture ends the KBBK exercise.
                self.board = p
                    .black_moves()
                    .find(|q| self.notation((p.bk, q.bk)) == token)?;
                self.turn = Turn::White;
            }
        }
        Some(())
    }
}

// As in the other training engines, both sides prolong the method. A draw
// outranks even the longest win for the defender. These values never enter
// the controller or change its set of choices.
#[derive(Default)]
struct Solver {
    cache: HashMap<(Position, State), u8>,
}

impl Solver {
    fn white(&mut self, p: Position, t: State) -> u8 {
        if let Some(d) = self.cache.get(&(p, t)) {
            return *d;
        }
        let d = choices(p, t)
            .into_iter()
            .map(|c| self.black(c.after, c.next).saturating_add(1))
            .max()
            .unwrap_or(DRAW);
        self.cache.insert((p, t), d);
        d
    }

    fn black(&mut self, p: Position, t: State) -> u8 {
        if p.can_capture() || p.stalemate() {
            return DRAW;
        }
        p.black_moves().map(|r| self.white(r, t)).max().unwrap_or(0)
    }

    fn best(&mut self, game: Game, args: &[&str]) -> Option<(String, u8)> {
        let p = game.board;
        let allowed = args
            .iter()
            .position(|&a| a == "searchmoves")
            .map(|i| &args[i + 1..]);
        let accept = |m| allowed.is_none_or(|list| list.contains(&game.notation(m).as_str()));
        let t = game.state;
        let (m, score) = match game.turn {
            Turn::White if p.drawn() => {
                // All legal moves draw at best. No method move exists.
                p.white_moves()
                    .map(|q| moved(p, q))
                    .find(|&m| accept(m))
                    .map(|m| (m, DRAW))?
            }
            Turn::White => choices(p, t)
                .into_iter()
                .map(|c| (moved(p, c.after), c))
                .filter(|&(m, _)| accept(m))
                .map(|(m, c)| (m, self.black(c.after, c.next).saturating_add(1)))
                .min_by_key(|&(m, d)| (DRAW - d, m))?,
            Turn::Black => {
                if let Some(s) = [p.dark, p.light]
                    .into_iter()
                    .find(|&s| p.black_targets() & bit(s) != 0 && accept((p.bk, s)))
                {
                    return Some((game.notation((p.bk, s)), DRAW));
                }
                p.black_moves()
                    .filter(|r| accept((p.bk, r.bk)))
                    .map(|r| ((p.bk, r.bk), self.white(r, t)))
                    .min_by_key(|&(m, d)| (DRAW - d, m))?
            }
        };
        Some((game.notation(m), score))
    }

    fn answer(&mut self, game: Option<Game>, args: &[&str]) -> String {
        let Some(g) = game else {
            println!(
                "info string Set up a KBBK training FEN with two bishops on opposite colours."
            );
            return "0000".into();
        };
        if g.restarted {
            println!(
                "info string Off-method move. Restarting the procedure after the defender's reply."
            );
        }
        let Some((m, score)) = self.best(g, args) else {
            return "0000".into();
        };
        if score == DRAW {
            println!("info score cp 0 pv {m}");
        } else {
            let sign = if g.turn == Turn::White { 1 } else { -1 };
            println!("info score mate {} pv {m}", sign * i32::from(score));
        }
        m
    }
}

fn main() {
    let mut game = None;
    let mut solver = Solver::default();
    let mut deferred = None;
    for line in io::stdin().lock().lines().map_while(Result::ok) {
        let args: Vec<_> = line.split_whitespace().collect();
        match args.as_slice() {
            ["uci"] => {
                println!("id name KBBK Central Pair development\nid author KBBK project\nuciok")
            }
            ["isready"] => println!("readyok"),
            ["ucinewgame"] => {
                game = None;
                deferred = None;
                solver.cache.clear();
            }
            ["position", args @ ..] => {
                game = Game::read(args);
                deferred = None;
            }
            ["go", args @ ..] => {
                let answer = solver.answer(game, args);
                if args.contains(&"infinite") || args.contains(&"ponder") {
                    deferred = Some(answer);
                } else {
                    println!("bestmove {answer}");
                }
            }
            ["stop"] | ["ponderhit"] => {
                if let Some(answer) = deferred.take() {
                    println!("bestmove {answer}");
                }
            }
            ["quit"] => break,
            _ => {}
        }
        if io::stdout().flush().is_err() {
            break;
        }
    }
}
