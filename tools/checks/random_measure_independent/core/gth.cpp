// GTH (Grassmann-Taksar-Heyman) state elimination for the expected absorption time
// of the chain written by tb.cpp. All arithmetic is on nonnegative numbers
// (pivots are sums of outgoing mass), so no cancellation occurs.
// Usage: gth <chain> <bits>   (bits=53 -> double; otherwise MPFR with that precision)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <queue>
#include <algorithm>
#include <mpfr.h>
using namespace std;

static mpfr_prec_t PREC = 256;
struct Mp {
    mpfr_t v;
    Mp() { mpfr_init2(v, PREC); mpfr_set_zero(v, 1); }
    Mp(double d) { mpfr_init2(v, PREC); mpfr_set_d(v, d, MPFR_RNDN); }
    Mp(const Mp& o) { mpfr_init2(v, PREC); mpfr_set(v, o.v, MPFR_RNDN); }
    Mp(Mp&& o) noexcept { v[0] = o.v[0]; o.v[0]._mpfr_d = nullptr; }
    Mp& operator=(const Mp& o) { mpfr_set(v, o.v, MPFR_RNDN); return *this; }
    Mp& operator=(Mp&& o) noexcept { if (this != &o) { if (v[0]._mpfr_d) mpfr_clear(v); v[0] = o.v[0]; o.v[0]._mpfr_d = nullptr; } return *this; }
    ~Mp() { if (v[0]._mpfr_d) mpfr_clear(v); }
};
static inline Mp operator*(const Mp& a, const Mp& b) { Mp r; mpfr_mul(r.v, a.v, b.v, MPFR_RNDN); return r; }
static inline Mp operator/(const Mp& a, const Mp& b) { Mp r; mpfr_div(r.v, a.v, b.v, MPFR_RNDN); return r; }
static inline Mp& operator+=(Mp& a, const Mp& b) { mpfr_add(a.v, a.v, b.v, MPFR_RNDN); return a; }
static inline Mp mpRatio(long num, long den) { Mp r; mpfr_set_si(r.v, num, MPFR_RNDN); mpfr_div_si(r.v, r.v, den, MPFR_RNDN); return r; }
static inline double ratioD(long num, long den) { return (double)num / (double)den; }

template <class T> struct Row { vector<pair<int, T>> out; T absorb, rew; };

template <class T, class MK>
static void run(const char* path, MK mk, bool isMp) {
    FILE* f = fopen(path, "rb");
    vector<Row<T>> rows;
    vector<vector<int>> in;
    long nnz0 = 0;
    while (true) {
        int32_t h[3];
        if (fread(h, 4, 3, f) != 3) break;
        Row<T> r;
        long den = 840L * h[0];
        r.absorb = mk(840L * h[1], den);
        r.rew = mk(1, 1);
        int me = rows.size();
        for (int e = 0; e < h[2]; e++) {
            int32_t x[2]; fread(x, 4, 2, f);
            if (x[0] == me) continue; // self-loop: dropped (GTH pivot is computed from off-diagonal mass)
            r.out.push_back({x[0], mk(x[1], den)});
        }
        nnz0 += r.out.size();
        rows.push_back(std::move(r));
    }
    fclose(f);
    int n = rows.size();
    in.assign(n, {});
    for (int i = 0; i < n; i++) for (auto& e : rows[i].out) in[e.first].push_back(i);
    vector<char> dead(n, 0);
    // min-degree ordering, lazy heap; state 0 (the start) is eliminated last
    auto deg = [&](int k) -> long { return (long)in[k].size() * (long)rows[k].out.size(); };
    priority_queue<pair<long, int>, vector<pair<long, int>>, greater<pair<long, int>>> pq;
    for (int k = 1; k < n; k++) pq.push({deg(k), k});
    long ops = 0, maxNnz = nnz0, curNnz = nnz0;
    int done = 0;
    vector<pair<int, T>> merged;
    while (!pq.empty()) {
        auto [d, k] = pq.top(); pq.pop();
        if (dead[k]) continue;
        // clean in[k]
        auto& ik = in[k];
        sort(ik.begin(), ik.end()); ik.erase(unique(ik.begin(), ik.end()), ik.end());
        ik.erase(remove_if(ik.begin(), ik.end(), [&](int i) { return dead[i] || i == k; }), ik.end());
        long nd = deg(k);
        if (nd > d) { pq.push({nd, k}); continue; }
        Row<T>& rk = rows[k];
        T S = rk.absorb;
        for (auto& e : rk.out) S += e.second;
        for (int i : ik) {
            Row<T>& ri = rows[i];
            // find and remove entry k
            auto it = lower_bound(ri.out.begin(), ri.out.end(), k, [](const pair<int, T>& a, int b) { return a.first < b; });
            if (it == ri.out.end() || it->first != k) continue; // stale
            T fct = it->second / S;
            ri.out.erase(it);
            ri.absorb += fct * rk.absorb;
            ri.rew += fct * rk.rew;
            merged.clear();
            merged.reserve(ri.out.size() + rk.out.size());
            size_t a = 0, b = 0;
            long before = ri.out.size();
            while (a < ri.out.size() || b < rk.out.size()) {
                if (b < rk.out.size() && rk.out[b].first == i) { b++; continue; } // would be a self-loop: drop
                if (b >= rk.out.size() || (a < ri.out.size() && ri.out[a].first < rk.out[b].first)) { merged.push_back(std::move(ri.out[a])); a++; }
                else if (a >= ri.out.size() || rk.out[b].first < ri.out[a].first) {
                    merged.push_back({rk.out[b].first, fct * rk.out[b].second}); in[rk.out[b].first].push_back(i); b++; ops++;
                } else { T add = fct * rk.out[b].second; ri.out[a].second += add; merged.push_back(std::move(ri.out[a])); a++; b++; ops++; }
            }
            ri.out.swap(merged);
            curNnz += (long)ri.out.size() - before;
            if (i != 0) pq.push({deg(i), i});
        }
        curNnz -= rk.out.size();
        for (auto& e : rk.out) if (!dead[e.first] && e.first != 0) pq.push({deg(e.first), e.first});
        dead[k] = 1;
        vector<pair<int, T>>().swap(rk.out);
        vector<int>().swap(in[k]);
        maxNnz = max(maxNnz, curNnz);
        done++;
        if (done % 50000 == 0) fprintf(stderr, "  eliminated %d/%d, nnz %ld, max %ld, ops %ld\n", done, n, curNnz, maxNnz, ops);
    }
    // only state 0 left: its remaining out-entries must all be self-loops (dropped)
    Row<T>& r0 = rows[0];
    for (auto& e : r0.out) if (!dead[e.first] && e.first != 0) { fprintf(stderr, "state left alive?\n"); exit(3); }
    T E = r0.rew / r0.absorb;
    fprintf(stderr, "states %d, initial nnz %ld, max nnz %ld, multiply-adds %ld\n", n, nnz0, maxNnz, ops);
    if constexpr (is_same<T, double>::value) printf("E = %.17g\n", E);
    else { mpfr_printf("E = %.60Rf\n", E.v); }
}

int main(int argc, char** argv) {
    int bits = argc > 2 ? atoi(argv[2]) : 53;
    if (bits == 53) run<double>(argv[1], ratioD, false);
    else { PREC = bits; run<Mp>(argv[1], mpRatio, true); }
}
