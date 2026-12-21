//! KBBK board mechanics. Squares run from a1 = 0 to h8 = 63.
//! The two bishops are identified by square colour, regardless of FEN order.

pub const NPOS: usize = 64 * 32 * 32 * 64;

#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
pub enum Turn {
    White,
    Black,
}

#[derive(Clone, Copy, Debug, Eq, Hash, PartialEq)]
pub struct Position {
    pub wk: u8,
    pub dark: u8,
    pub light: u8,
    pub bk: u8,
}

#[inline]
pub const fn bit(s: u8) -> u64 {
    1u64 << s
}

const fn dark_square(s: u8) -> bool {
    (s ^ (s >> 3)) & 1 == 0
}

fn squares(mut mask: u64) -> impl Iterator<Item = u8> + Clone {
    std::iter::from_fn(move || {
        if mask == 0 {
            return None;
        }
        let s = mask.trailing_zeros() as u8;
        mask &= mask - 1;
        Some(s)
    })
}

const KINGS: [u64; 64] = {
    let mut attacks = [0; 64];
    let mut s = 0;
    while s < 64 {
        let mut t = 0;
        while t < 64 {
            if s != t && (s % 8u8).abs_diff(t % 8) <= 1 && (s / 8).abs_diff(t / 8) <= 1 {
                attacks[s as usize] |= bit(t);
            }
            t += 1;
        }
        s += 1;
    }
    attacks
};

#[inline]
pub fn king_attacks(s: u8) -> u64 {
    KINGS[s as usize]
}

// Diagonal rays up the board, then down the board.
const RAYS: [[u64; 4]; 64] = {
    let mut rays = [[0; 4]; 64];
    let mut s = 0;
    while s < 64 {
        let mut d = 0;
        while d < 4 {
            let (dx, dy) = [(1, 1), (-1, 1), (1, -1), (-1, -1)][d];
            let mut x = s % 8 + dx;
            let mut y = s / 8 + dy;
            while x >= 0 && x < 8 && y >= 0 && y < 8 {
                rays[s as usize][d] |= bit((8 * y + x) as u8);
                x += dx;
                y += dy;
            }
            d += 1;
        }
        s += 1;
    }
    rays
};

/// Include the first blocker on each diagonal. Remove the continuation of
/// each ray from that blocker. On an empty ray use h8 for upward travel or
/// a1 for downward travel, since the corresponding continuation is empty.
#[inline]
pub fn bishop_attacks(s: u8, occupied: u64) -> u64 {
    let [ne, nw, se, sw] = RAYS[s as usize];
    let up = |ray: u64| ((ray & occupied) | bit(63)).trailing_zeros() as usize;
    let down = |ray: u64| 63 - ((ray & occupied) | bit(0)).leading_zeros() as usize;
    (ne ^ RAYS[up(ne)][0])
        | (nw ^ RAYS[up(nw)][1])
        | (se ^ RAYS[down(se)][2])
        | (sw ^ RAYS[down(sw)][3])
}

impl Position {
    #[inline]
    pub fn bishops(self) -> u64 {
        bit(self.dark) | bit(self.light)
    }

    #[inline]
    pub fn occupied(self) -> u64 {
        bit(self.wk) | self.bishops() | bit(self.bk)
    }

    /// The player who just moved must have left their own king out of check.
    pub fn valid(self, turn: Turn) -> bool {
        self.wk < 64
            && self.bk < 64
            && self.dark < 64
            && self.light < 64
            && dark_square(self.dark)
            && !dark_square(self.light)
            && self.occupied().count_ones() == 4
            && king_attacks(self.wk) & bit(self.bk) == 0
            && (turn == Turn::Black || !self.check())
    }

    /// Black in check, assuming separated kings.
    #[inline]
    pub fn check(self) -> bool {
        bishop_attacks(self.bk, bit(self.wk)) & self.bishops() != 0
    }

    /// All legal White moves, including moves that leave a bishop en prise.
    pub fn white_moves(self) -> impl Iterator<Item = Self> + Clone {
        let occupied = self.occupied();
        let king = king_attacks(self.wk) & !king_attacks(self.bk) & !occupied;
        let dark = bishop_attacks(self.dark, occupied) & !occupied;
        let light = bishop_attacks(self.light, occupied) & !occupied;
        squares(king)
            .map(move |wk| Self { wk, ..self })
            .chain(squares(dark).map(move |dark| Self { dark, ..self }))
            .chain(squares(light).map(move |light| Self { light, ..self }))
    }

    /// Include captures. Vacate Black's square before tracing the diagonals.
    /// The bishops occupy opposite colours, so only White's king blocks them.
    #[inline]
    pub fn black_targets(self) -> u64 {
        let attacked = king_attacks(self.wk)
            | bishop_attacks(self.dark, bit(self.wk))
            | bishop_attacks(self.light, bit(self.wk));
        king_attacks(self.bk) & !attacked
    }

    /// Noncapturing replies only. A capture leaves the four-piece domain.
    pub fn black_moves(self) -> impl Iterator<Item = Self> + Clone {
        squares(self.black_targets() & !self.bishops()).map(move |bk| Self { bk, ..self })
    }

    /// Neither bishop can defend the other.
    #[inline]
    pub fn can_capture(self) -> bool {
        king_attacks(self.bk) & self.bishops() & !king_attacks(self.wk) != 0
    }

    #[inline]
    pub fn mate(self) -> bool {
        self.check() && self.black_targets() == 0
    }

    #[inline]
    pub fn stalemate(self) -> bool {
        !self.check() && self.black_targets() == 0
    }

    /// Drawn legal White starts. In either family, saving the attacked
    /// bishop leaves Black stalemated.
    pub fn drawn(self) -> bool {
        self.corner_pattern(Turn::White)
    }

    /// The extra Black-to-move draw, excluding captures and stalemates.
    /// In the a1 orientation Black plays Kb1, trapping the corner bishop.
    pub fn trap(self) -> bool {
        self.corner_pattern(Turn::Black)
    }

    fn corner_pattern(self, turn: Turn) -> bool {
        // Reflect the corner nearest Black to a1, then try both adjacent edges.
        let corner =
            (if self.bk % 8 >= 4 { 7 } else { 0 }) | (if self.bk / 8 >= 4 { 56 } else { 0 });
        let (same, other) = if dark_square(corner) {
            (self.dark, self.light)
        } else {
            (self.light, self.dark)
        };
        let (bk, wk, other) = (self.bk ^ corner, self.wk ^ corner, other ^ corner);
        let matches_edge = |bk, wk, other| {
            // Ba1 and the second bishop on the b3–g8 diagonal.
            let trapped = same == corner && matches!(other, 17 | 26 | 35 | 44 | 53 | 62);
            match (turn, bk) {
                // Black Ka1, White Ba2 and Kc1 or Kc2.
                (Turn::White, 0) => other == 8 && matches!(wk, 2 | 10),
                // Black Kb1, White Kc3, Kd1 or Kd2.
                (Turn::White, 1) => trapped && matches!(wk, 18 | 3 | 11),
                // Black Kc1, White Kc3.
                (Turn::Black, 2) => trapped && wk == 18,
                _ => false,
            }
        };
        let transpose = |s: u8| s % 8 * 8 + s / 8;
        matches_edge(bk, wk, other) || matches_edge(transpose(bk), transpose(wk), transpose(other))
    }

    /// Dense index over all placements before filtering for legality.
    #[inline]
    pub fn index(self) -> usize {
        (((self.wk as usize * 32 + self.dark as usize / 2) * 32 + self.light as usize / 2) * 64)
            + self.bk as usize
    }

    /// Each consecutive pair of squares contains one square of each colour.
    #[inline]
    pub fn from_index(index: usize) -> Self {
        assert!(index < NPOS);
        let dark = ((index >> 11) & 31) as u8 * 2;
        let light = ((index >> 6) & 31) as u8 * 2;
        Self {
            wk: (index >> 16) as u8,
            dark: dark + u8::from(!dark_square(dark)),
            light: light + u8::from(dark_square(light)),
            bk: (index & 63) as u8,
        }
    }

    /// Parse a six-field FEN. Counters are checked for syntax and discarded.
    pub fn parse(fen: &str) -> Option<(Self, Turn)> {
        let mut fields = fen.split_whitespace();
        let board = fields.next()?;
        let turn = match fields.next()? {
            "w" => Turn::White,
            "b" => Turn::Black,
            _ => return None,
        };
        if fields.next()? != "-" || fields.next()? != "-" {
            return None;
        }
        let counter = |s: &str| {
            if !s.bytes().all(|c| c.is_ascii_digit()) {
                return None;
            }
            s.parse::<u32>().ok()
        };
        counter(fields.next()?)?;
        if counter(fields.next()?)? == 0 || fields.next().is_some() {
            return None;
        }

        let (mut wk, mut dark, mut light, mut bk) = (None, None, None, None);
        let mut rows = board.split('/');
        for rank in (0..8).rev() {
            let mut file = 0;
            let mut digit = false;
            for c in rows.next()?.bytes() {
                if file >= 8 {
                    return None;
                }
                if (b'1'..=b'8').contains(&c) && !digit {
                    file += c - b'0';
                    digit = true;
                    continue;
                }
                let s = rank * 8 + file;
                let slot = match c {
                    b'K' => &mut wk,
                    b'k' => &mut bk,
                    b'B' if dark_square(s) => &mut dark,
                    b'B' => &mut light,
                    _ => return None,
                };
                if slot.replace(s).is_some() {
                    return None;
                }
                file += 1;
                digit = false;
            }
            if file != 8 {
                return None;
            }
        }
        let pos = Self {
            wk: wk?,
            dark: dark?,
            light: light?,
            bk: bk?,
        };
        (rows.next().is_none() && pos.valid(turn)).then_some((pos, turn))
    }

    /// Emit a fresh FEN with no castling, en passant or prior clock history.
    pub fn fen(self, turn: Turn) -> String {
        let mut board = [b'.'; 64];
        board[self.wk as usize] = b'K';
        board[self.dark as usize] = b'B';
        board[self.light as usize] = b'B';
        board[self.bk as usize] = b'k';
        let mut fen = String::new();
        for row in board.chunks_exact(8).rev() {
            if !fen.is_empty() {
                fen.push('/');
            }
            let mut empty = 0;
            for &piece in row {
                if piece == b'.' {
                    empty += 1;
                } else {
                    if empty > 0 {
                        fen.push((b'0' + empty) as char);
                        empty = 0;
                    }
                    fen.push(piece as char);
                }
            }
            if empty > 0 {
                fen.push((b'0' + empty) as char);
            }
        }
        fen.push_str(match turn {
            Turn::White => " w - - 0 1",
            Turn::Black => " b - - 0 1",
        });
        fen
    }
}
