// Dense GTH elimination (all operations on nonnegative numbers, pivots computed as sums),
// mixed-precision iterative refinement on the RAW chain, and an exact integer certificate
// (Lyapunov / expected-decrease bounds) on the RAW chain.

struct Factor { m: usize, a: Vec<f64>, piv: Vec<f64> }

// exact row representation: (target, numerator k) with probability k/(nw*840); mates counted separately
fn row_exact(ch: &Chain, s: usize) -> (u64, Vec<(u32, u64)>, u64) {
    let mv = &ch.moves[s];
    let den = mv.len() as u64 * 840;
    let mut num: FxMap<u32, u64> = FxMap::default();
    let mut mates = 0u64;
    for m in mv {
        match m {
            None => mates += 840,
            Some(tg) => { let w = 840 / tg.len() as u64; for &j in tg { *num.entry(j).or_insert(0) += w; } }
        }
    }
    let mut v: Vec<(u32, u64)> = num.into_iter().collect();
    v.sort();
    (den, v, mates)
}

fn factor(ch: &Chain) -> Factor {
    let m = ch.states.len();
    let mut a = vec![0f64; m * m];
    let mut ab = vec![0f64; m];
    for s in 0..m {
        let (den, v, mates) = row_exact(ch, s);
        let mut tot = mates;
        for (j, k) in v {
            // a symmetric class can map a move back to its own class: keep it as a self loop?  GTH never
            // needs the diagonal (1-P(k,k) is the sum of the rest), so a self loop is simply dropped.
            tot += k;
            if j as usize != s { a[s * m + j as usize] = k as f64 / den as f64; }
        }
        assert_eq!(tot, den);
        ab[s] = mates as f64 / den as f64;
    }
    let mut piv = vec![0f64; m];
    let threads = 8usize;
    let t0 = Instant::now();
    for k in 0..m {
        let (top, bot) = a.split_at_mut((k + 1) * m);
        let rowk = &top[k * m..(k + 1) * m];
        let mut p = ab[k];
        for j in k + 1..m { p += rowk[j]; }
        piv[k] = p;
        let abk = ab[k];
        let (_, abot) = ab.split_at_mut(k + 1);
        let rows = m - k - 1;
        if rows == 0 { break; }
        let work = |chunk: &mut [f64], abc: &mut [f64]| {
            for (r, row) in chunk.chunks_mut(m).enumerate() {
                let x = row[k];
                if x == 0.0 { continue; }
                let w = x / p;
                row[k] = w; // store multiplier
                abc[r] += w * abk;
                let (dst, src) = (&mut row[k + 1..], &rowk[k + 1..]);
                for (d, s) in dst.iter_mut().zip(src) { *d += w * s; } // diagonal entry gets garbage, never read
            }
        };
        if rows < 64 {
            work(bot, abot);
        } else {
            let per = (rows + threads - 1) / threads;
            std::thread::scope(|sc| {
                for (chunk, abc) in bot.chunks_mut(per * m).zip(abot.chunks_mut(per)) {
                    sc.spawn(move || work(chunk, abc));
                }
            });
        }
        if k % 2000 == 0 && k > 0 { eprintln!("    dense GTH: pivot {k}/{m} {:.1}s", t0.elapsed().as_secs_f64()); }
    }
    Factor { m, a, piv }
}

fn solve(f: &Factor, rhs: &[f64]) -> Vec<f64> {
    let m = f.m;
    let mut c = rhs.to_vec();
    for k in 0..m {
        let ck = c[k];
        if ck == 0.0 { continue; }
        for i in k + 1..m { c[i] += f.a[i * m + k] * ck; }
    }
    let mut e = vec![0f64; m];
    for k in (0..m).rev() {
        let row = &f.a[k * m..(k + 1) * m];
        let mut s = c[k];
        for j in k + 1..m { s += row[j] * e[j]; }
        e[k] = s / f.piv[k];
    }
    e
}

fn dd_to_u128_scaled(x: DD, k: i32) -> u128 {
    let sc = 2f64.powi(k);
    let hi = x.hi * sc;
    let lo = x.lo * sc;
    let a = hi.round() as i128 + ((hi - hi.round()) + lo).round() as i128;
    assert!(a >= 0);
    a as u128
}

fn rat_dec(a: u128, b: u128, nd: usize) -> String {
    let mut s = format!("{}.", a / b);
    let mut r = a % b;
    for _ in 0..nd { r *= 10; s.push((b'0' + (r / b) as u8) as char); r %= b; }
    s
}

fn solve_and_certify(t: &Table, raw: &Chain, start_raw: usize, doc: &str) -> f64 {
    // ---- reachable maxima (for the doc's (D, M) bound check)
    let maxdtm = raw.states.iter().map(|&s| t.dtm_w[s]).max().unwrap();
    let maxlegal = raw.states.iter().map(|&s| white_moves(t.pc, s).len()).max().unwrap();
    println!("  over reachable White positions: max DTM {maxdtm}, max legal White moves {maxlegal}");
    // ---- lumped (symmetry-quotient) chain, used only to obtain a candidate solution
    let cls = build_chain(t, start_raw, true);
    let m = cls.states.len();
    println!("  quotient chain (used only as a solver/preconditioner): {m} states");
    let cid: FxMap<usize, u32> = cls.states.iter().enumerate().map(|(i, &s)| (s, i as u32)).collect();
    let rawcls: Vec<u32> = raw.states.iter().map(|&s| cid[&canon(s)]).collect();
    assert_eq!(rawcls[0], 0);
    let t0 = Instant::now();
    let f = factor(&cls);
    println!("  dense GTH factorization: {:.1}s", t0.elapsed().as_secs_f64());
    let e64 = solve(&f, &vec![1.0; m]);
    let s64 = format!("{:.6}", e64[0]);
    println!("  E(start), f64 GTH        = {:.16e}", e64[0]);
    println!("     digits agreeing with document: {}", agree_digits(&s64, doc));
    // ---- iterative refinement: residual computed in double-double on the RAW chain
    let mut v: Vec<DD> = e64.iter().map(|&x| DD { hi: x, lo: 0.0 }).collect();
    let raw_rows: Vec<(u64, Vec<(u32, u64)>, u64)> = (0..raw.states.len()).map(|s| row_exact(raw, s)).collect();
    for it in 0..6 {
        let mut rc = vec![f64::NAN; m];
        let mut rmax = 0f64; let mut asym = 0f64;
        for (s, (den, row, _)) in raw_rows.iter().enumerate() {
            let mut acc = DD::from_u64(0);
            for &(j, k) in row { acc = acc + DD::from_u64(k) * v[rawcls[j as usize] as usize]; }
            let r = DD::from_u64(1) - v[rawcls[s] as usize] + acc / DD::from_u64(*den);
            let c = rawcls[s] as usize;
            let rf = r.hi + r.lo;
            if rc[c].is_nan() { rc[c] = rf; } else { asym = asym.max((rc[c] - rf).abs()); }
            rmax = rmax.max(rf.abs());
        }
        println!("  refinement {it}: max |residual| on raw chain = {:.3e}  (max spread of residual within a symmetry class = {:.1e})", rmax, asym);
        if rmax < 1e-29 { break; }
        let d = solve(&f, &rc);
        for i in 0..m { v[i] = v[i] + DD { hi: d[i], lo: 0.0 }; }
    }
    let sdd = dd_to_string(v[0], 22);
    println!("  E(start), refined (DD)   = {sdd}");
    println!("     digits agreeing with document: {}", agree_digits(&sdd, doc));
    // ---- 256-bit exact iterative refinement and certificate on the RAW chain.
    // Score V(s) = Vi(s) / 2^128 with integer Vi; expected decrease d(s) = V(s) - (QV)(s) computed exactly.
    let mut vi: Vec<U256> = v.iter().map(|x| sadd_to(f64_scaled128(x.hi).mag, f64_scaled128(x.lo))).collect();
    let mut cert = None;
    for it in 0..8 {
        let mut rc = vec![f64::NAN; m];
        let mut rmax = 0f64;
        let (mut ln, mut ld, mut un, mut ud) = (S256 { neg: false, mag: U256::zero() }, 0u64, S256 { neg: false, mag: U256::zero() }, 0u64);
        for (s, (den, row, _)) in raw_rows.iter().enumerate() {
            let mut b = U256::zero();
            for &(j, k) in row { b = b.add(vi[rawcls[j as usize] as usize].mul_small(k)); }
            let a = vi[rawcls[s] as usize].mul_small(*den);
            let num = sdiff(a, b); // d(s) = num / (den * 2^128)
            if ld == 0 || frac_lt(num, *den, ln, ld) { ln = num; ld = *den; }
            if ud == 0 || frac_lt(un, ud, num, *den) { un = num; ud = *den; }
            // residual 1 - d(s) = (den*2^128 - num) / (den*2^128)
            let one = U256 { hi: *den as u128, lo: 0 };
            let r = if num.neg { S256 { neg: false, mag: one.add(num.mag) } } else { sdiff(one, num.mag) };
            let rf = (if r.neg { -1.0 } else { 1.0 }) * r.mag.to_f64() / (*den as f64 * 2f64.powi(128));
            let c = rawcls[s] as usize;
            if rc[c].is_nan() { rc[c] = rf; }
            rmax = rmax.max(rf.abs());
        }
        println!("  256-bit refinement {it}: max |1 - d(s)| over raw chain = {:.3e}", rmax);
        cert = Some((ln, ld, un, ud));
        if rmax < 1e-36 || it == 7 { break; }
        let d = solve(&f, &rc);
        for i in 0..m { vi[i] = sadd_to(vi[i], f64_scaled128(d[i])); }
    }
    let (ln, ld, un, ud) = cert.unwrap();
    assert!(!ln.neg && ln.mag != U256::zero(), "decrease not positive");
    let v0 = vi[0];
    println!("  exact certificate on raw chain ({} states), score V = Vi/2^128:", raw.states.len());
    println!("     V(start)*2^128 = {}", v0.dec());
    println!("     L = {} / ({} * 2^128)", ln.mag.dec(), ld);
    println!("     U = {} / ({} * 2^128)", un.mag.dec(), ud);
    // E >= V0/U = v0*ud/un ; E <= V0/L = v0*ld/ln
    let lo = rat_dec256(v0.mul_small(ud), un.mag, 40);
    let hi = rat_dec256(v0.mul_small(ld), ln.mag, 40);
    println!("     lower bound E >= {lo}");
    println!("     upper bound E <= {hi}");
    let common = lo.chars().zip(hi.chars()).take_while(|(a, b)| a == b).count();
    println!("     certified (truncated) prefix: {}", &lo[..common]);
    println!("     document value:               {doc}");
    let ok = doc.starts_with(&lo[..common]) || lo[..common].starts_with(doc);
    println!("     document consistent with certified prefix: {ok}; certified sig. digits shared with document: {}", agree_digits(&lo[..common], doc));
    v[0].hi
}
