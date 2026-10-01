//! Material-independent board primitives shared by KRK and KQK.
//!
//! Nothing in this module knows whether the white long-range piece is a rook
//! or a queen, and no method rule belongs here.  Piece attacks, legal move
//! generation, cages, controllers, and audits remain in their material or
//! method modules.

#[inline]
pub fn fx(s: u8) -> i32 {
    (s % 8) as i32
}

#[inline]
pub fn fy(s: u8) -> i32 {
    (s / 8) as i32
}

#[inline]
pub fn mk(x: i32, y: i32) -> u8 {
    (y * 8 + x) as u8
}

#[inline]
pub fn on(x: i32, y: i32) -> bool {
    (0..8).contains(&x) && (0..8).contains(&y)
}

#[inline]
pub fn adjacent(a: u8, b: u8) -> bool {
    let dx = (fx(a) - fx(b)).abs();
    let dy = (fy(a) - fy(b)).abs();
    dx.max(dy) == 1
}

pub fn fen_three(wk: u8, wp: u8, piece: u8, bk: u8, wtm: bool) -> String {
    let mut b = [b'.'; 64];
    b[wk as usize] = b'K';
    b[wp as usize] = piece;
    b[bk as usize] = b'k';
    let mut s = String::new();
    for rank in (0..8).rev() {
        let mut empty = 0;
        for file in 0..8 {
            let c = b[rank * 8 + file];
            if c == b'.' {
                empty += 1;
            } else {
                if empty > 0 {
                    s.push_str(&empty.to_string());
                    empty = 0;
                }
                s.push(c as char);
            }
        }
        if empty > 0 {
            s.push_str(&empty.to_string());
        }
        if rank > 0 {
            s.push('/');
        }
    }
    s.push(' ');
    s.push(if wtm { 'w' } else { 'b' });
    s.push_str(" - - 0 1");
    s
}

pub fn name(s: u8) -> String {
    format!("{}{}", (b'a' + fx(s) as u8) as char, fy(s) + 1)
}

#[inline]
pub fn idx(wk: u8, wp: u8, bk: u8) -> usize {
    (wk as usize) * 4096 + (wp as usize) * 64 + bk as usize
}

pub fn unidx(i: usize) -> (u8, u8, u8) {
    ((i / 4096) as u8, ((i / 64) % 64) as u8, (i % 64) as u8)
}

pub const NPOS: usize = 64 * 64 * 64;
