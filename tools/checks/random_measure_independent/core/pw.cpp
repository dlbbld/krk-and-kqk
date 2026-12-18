// Extrapolated Neumann series for E = (I-Q)^{-1} 1 on the chain written by tb.cpp.
//   a_n = Q^n r  (r = immediate-mate probability; a_n(s) = Pr(mate exactly on White move n+1))
//   u_n = Q^n 1 = 1 - sum_{k<n} a_k   (survival)
//   V_n = sum_{k<n} u_k
//   E = V_n + sum_{k>=n} u_k  ~=  V_n + u_n / rho,  rho = a_n(s0)/u_n(s0)  once a_n is aligned with the Perron vector.
// Mode "d": double precision (exploration).  Mode "x": 320-bit fixed point; writes integer witness
// V_int(s) = floor(2^K * Eest(s)) to <out> for the exact checker.
// Usage: pw <chain> d <iters>  |  pw <chain> x <iters> <out> <Kbits>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <thread>
#include <atomic>
#include <cmath>
#include <algorithm>
#include <gmp.h>
#include <mpfr.h>
using namespace std;
typedef unsigned __int128 u128;

struct Chain { vector<int> nW, mates; vector<long> off; vector<int> tgt, cnt; int n; };
static Chain load(const char* p) {
    Chain c; FILE* f = fopen(p, "rb"); c.off.push_back(0);
    while (true) { int32_t h[3]; if (fread(h, 4, 3, f) != 3) break; c.nW.push_back(h[0]); c.mates.push_back(h[1]);
        for (int e = 0; e < h[2]; e++) { int32_t x[2]; fread(x, 4, 2, f); c.tgt.push_back(x[0]); c.cnt.push_back(x[1]); }
        c.off.push_back(c.tgt.size()); }
    fclose(f); c.n = c.nW.size(); return c;
}
template <class F> static void parFor(int n, F f) {
    int T = thread::hardware_concurrency(); vector<thread> th; atomic<int> nx(0);
    for (int t = 0; t < T; t++) th.emplace_back([&]() { while (true) { int s = nx.fetch_add(4096); if (s >= n) break; int e = min(n, s + 4096); for (int i = s; i < e; i++) f(i); } });
    for (auto& t : th) t.join();
}

static void runDouble(const Chain& c, long iters) {
    int n = c.n; vector<double> a(n), a2(n), u(n, 1.0), V(n, 0.0);
    for (int s = 0; s < n; s++) a[s] = (double)c.mates[s] / c.nW[s];
    for (long it = 1; it <= iters; it++) {
        for (int s = 0; s < n; s++) { V[s] += u[s]; u[s] -= a[s]; }
        parFor(n, [&](int s) { double acc = 0; for (long e = c.off[s]; e < c.off[s + 1]; e++) acc += c.cnt[e] * a[c.tgt[e]]; a2[s] = acc / (840.0 * c.nW[s]); });
        a.swap(a2);
        if (it % (iters / 20) == 0 || it == iters) {
            double mn = 1e300, mx = 0; for (int s = 0; s < n; s++) { double r = a[s] / u[s]; mn = min(mn, r); mx = max(mx, r); }
            double rho = a[0] / u[0];
            printf("iter %ld rho(s0) %.6e spread %.3e Eest %.15e\n", it, rho, (mx - mn) / rho, V[0] + u[0] / rho);
            fflush(stdout);
        }
    }
}

// ---------- fixed point: value = sum_i l[i] * 2^{-64 i}, l[0] integer part ----------
const int L = 5; // 1 integer limb + 4 fractional limbs = 256 fractional bits
struct FX { uint64_t l[L]; };
static inline void fxZero(FX& x) { memset(x.l, 0, sizeof x.l); }
static inline void fxAddMul(FX& acc, const FX& x, uint64_t c) { // acc += c*x
    u128 carry = 0;
    for (int i = L - 1; i >= 0; i--) { u128 t = (u128)x.l[i] * c + acc.l[i] + carry; acc.l[i] = (uint64_t)t; carry = t >> 64; }
}
static inline void fxDiv(FX& x, uint64_t d) { u128 rem = 0; for (int i = 0; i < L; i++) { u128 cur = (rem << 64) | x.l[i]; x.l[i] = (uint64_t)(cur / d); rem = cur % d; } }
static inline void fxAdd(FX& a, const FX& b) { u128 carry = 0; for (int i = L - 1; i >= 0; i--) { u128 t = (u128)a.l[i] + b.l[i] + carry; a.l[i] = (uint64_t)t; carry = t >> 64; } }
static inline void fxSub(FX& a, const FX& b) { // a -= b, requires a>=b
    uint64_t borrow = 0; for (int i = L - 1; i >= 0; i--) { uint64_t bi = b.l[i] + borrow; uint64_t nb = (bi < borrow) || (a.l[i] < bi); a.l[i] -= bi; borrow = nb; } }
static void fxToMpfr(mpfr_t r, const FX& x) {
    mpz_t z; mpz_init(z); mpz_import(z, L, 1, 8, 0, 0, x.l); mpfr_set_z(r, z, MPFR_RNDN); mpfr_div_2ui(r, r, 64 * (L - 1), MPFR_RNDN); mpz_clear(z);
}
static double fxD(const FX& x) { double v = 0, s = 1; for (int i = 0; i < L; i++) { v += x.l[i] * s; s /= 18446744073709551616.0; } return v; }
// for tiny values: relative-accurate double via mpfr
static double fxDr(const FX& x) { mpfr_t r; mpfr_init2(r, 400); fxToMpfr(r, x); double v = mpfr_get_d(r, MPFR_RNDN); mpfr_clear(r); return v; }

static void runFixed(const Chain& c, long iters, const char* out, int K) {
    int n = c.n; vector<FX> a(n), a2(n), u(n), V(n);
    for (int s = 0; s < n; s++) { fxZero(a[s]); a[s].l[0] = c.mates[s]; fxDiv(a[s], c.nW[s]); fxZero(u[s]); u[s].l[0] = 1; fxZero(V[s]); }
    mpfr_t A, U, Vv, E; mpfr_inits2(1200, A, U, Vv, E, (mpfr_ptr)0);
    for (long it = 1; it <= iters; it++) {
        for (int s = 0; s < n; s++) { fxAdd(V[s], u[s]); fxSub(u[s], a[s]); }
        parFor(n, [&](int s) { FX acc; fxZero(acc); for (long e = c.off[s]; e < c.off[s + 1]; e++) fxAddMul(acc, a[c.tgt[e]], c.cnt[e]); fxDiv(acc, 840ULL * c.nW[s]); a2[s] = acc; });
        a.swap(a2);
        if (it % 200 == 0 || it == iters) {
            fxToMpfr(A, a[0]); fxToMpfr(U, u[0]); fxToMpfr(Vv, V[0]);
            mpfr_div(E, U, A, MPFR_RNDN); mpfr_mul(E, E, U, MPFR_RNDN); mpfr_add(E, E, Vv, MPFR_RNDN);
            double rho0 = fxDr(a[0]) / fxD(u[0]); double mn = 1e300, mx = 0;
            for (int s = 0; s < n; s += max(1, n / 20000)) { double r = fxDr(a[s]) / fxD(u[s]) / rho0; mn = min(mn, r); mx = max(mx, r); }
            mpfr_fprintf(stderr, "iter %ld spread(sampled, double) %.3e Eest %.45Rf\n", it, mx - mn, E);
        }
    }
    // witness: Eest(s) = V(s) + u(s) * G,  G = u(s0)/a(s0)
    mpfr_t G, T; mpfr_inits2(1200, G, T, (mpfr_ptr)0);
    fxToMpfr(A, a[0]); fxToMpfr(U, u[0]); mpfr_div(G, U, A, MPFR_RNDN);
    FILE* f = fopen(out, "w"); mpz_t z; mpz_init(z);
    for (int s = 0; s < n; s++) {
        fxToMpfr(U, u[s]); fxToMpfr(Vv, V[s]); mpfr_mul(T, U, G, MPFR_RNDN); mpfr_add(T, T, Vv, MPFR_RNDN);
        mpfr_mul_2ui(T, T, K, MPFR_RNDN); mpfr_get_z(z, T, MPFR_RNDD);
        mpz_out_str(f, 16, z); fputc('\n', f);
    }
    fclose(f);
}

int main(int argc, char** argv) {
    Chain c = load(argv[1]);
    long iters = atol(argv[3]);
    if (argv[2][0] == 'd') runDouble(c, iters); else runFixed(c, iters, argv[4], atoi(argv[5]));
}
