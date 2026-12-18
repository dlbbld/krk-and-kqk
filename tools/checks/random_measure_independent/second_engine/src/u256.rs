// Minimal unsigned 256-bit integer for the exact certificate.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Debug)]
struct U256 { hi: u128, lo: u128 } // field order makes derived Ord lexicographic = numeric
const M64: u128 = (1u128 << 64) - 1;
impl U256 {
    fn zero() -> U256 { U256 { hi: 0, lo: 0 } }
    fn from_u128(x: u128) -> U256 { U256 { hi: 0, lo: x } }
    fn add(self, b: U256) -> U256 {
        let (lo, c) = self.lo.overflowing_add(b.lo);
        U256 { hi: self.hi.checked_add(b.hi).unwrap().checked_add(c as u128).unwrap(), lo }
    }
    fn sub(self, b: U256) -> U256 {
        assert!(self >= b);
        let (lo, bw) = self.lo.overflowing_sub(b.lo);
        U256 { hi: self.hi - b.hi - bw as u128, lo }
    }
    fn mul_small(self, m: u64) -> U256 {
        let m = m as u128;
        let l0 = (self.lo & M64) * m; let l1 = (self.lo >> 64) * m;
        let h0 = (self.hi & M64) * m; let h1 = (self.hi >> 64) * m;
        let limb0 = l0 & M64; let t = l1 + (l0 >> 64);
        let limb1 = t & M64; let t = h0 + (t >> 64);
        let limb2 = t & M64; let t = h1 + (t >> 64);
        assert!(t >> 64 == 0, "U256 overflow");
        U256 { hi: (t << 64) | limb2, lo: (limb1 << 64) | limb0 }
    }
    fn shl1(self) -> U256 { U256 { hi: (self.hi << 1) | (self.lo >> 127), lo: self.lo << 1 } }
    fn bit(self, i: u32) -> bool { if i >= 128 { (self.hi >> (i - 128)) & 1 == 1 } else { (self.lo >> i) & 1 == 1 } }
    fn divrem(self, d: U256) -> (U256, U256) {
        assert!(d != U256::zero());
        let mut q = U256::zero(); let mut r = U256::zero();
        for i in (0..256).rev() {
            assert!(r.hi >> 127 == 0);
            r = r.shl1();
            if self.bit(i) { r.lo |= 1; }
            q = q.shl1();
            if r >= d { r = r.sub(d); q.lo |= 1; }
        }
        (q, r)
    }
    fn to_f64(self) -> f64 { self.hi as f64 * 2f64.powi(128) + self.lo as f64 }
    fn dec(self) -> String {
        if self == U256::zero() { return "0".into(); }
        let mut s = Vec::new(); let mut x = self; let ten = U256::from_u128(10);
        while x != U256::zero() { let (q, r) = x.divrem(ten); s.push((b'0' + r.lo as u8) as char); x = q; }
        s.iter().rev().collect()
    }
}
// signed value
#[derive(Clone, Copy, Debug)]
struct S256 { neg: bool, mag: U256 }
fn sdiff(a: U256, b: U256) -> S256 { if a >= b { S256 { neg: false, mag: a.sub(b) } } else { S256 { neg: true, mag: b.sub(a) } } }
fn sadd_to(v: U256, delta: S256) -> U256 { if delta.neg { v.sub(delta.mag) } else { v.add(delta.mag) } }
// exact integer nearest to x * 2^128 (x finite f64), signed
fn f64_scaled128(x: f64) -> S256 {
    if x == 0.0 { return S256 { neg: false, mag: U256::zero() }; }
    let bits = x.to_bits();
    let neg = bits >> 63 == 1;
    let exp = ((bits >> 52) & 0x7ff) as i32;
    let man = if exp == 0 { (bits & ((1 << 52) - 1)) << 1 } else { (bits & ((1 << 52) - 1)) | (1 << 52) } as u128;
    let e = exp - 1075 + 128; // x*2^128 = man * 2^e
    let mag = if e >= 0 {
        let mut v = U256::from_u128(man);
        for _ in 0..e { v = v.shl1(); }
        v
    } else if e > -128 {
        let sh = (-e) as u32;
        let q = man >> sh; let rem = man & ((1u128 << sh) - 1); let half = 1u128 << (sh - 1);
        U256::from_u128(if rem >= half { q + 1 } else { q })
    } else { U256::zero() };
    S256 { neg, mag }
}
fn rat_dec256(a: U256, b: U256, nd: usize) -> String {
    let (q, mut r) = a.divrem(b);
    let mut s = format!("{}.", q.dec());
    for _ in 0..nd { r = r.mul_small(10); let (d, rr) = r.divrem(b); s.push((b'0' + d.lo as u8) as char); r = rr; }
    s
}
// compare n1/d1 < n2/d2 for nonnegative-denominator fractions with signed numerators
fn frac_lt(n1: S256, d1: u64, n2: S256, d2: u64) -> bool {
    let a = n1.mag.mul_small(d2); let b = n2.mag.mul_small(d1);
    match (n1.neg, n2.neg) {
        (true, false) => !(a == U256::zero() && b == U256::zero()),
        (false, true) => false,
        (false, false) => a < b,
        (true, true) => a > b,
    }
}
