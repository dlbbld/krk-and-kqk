// Independent tablebase + random-winning-play chain builder.
// Written from the specification in decisions/random-measure.md only.
// Usage: tb <KQK|KRK|KBNK|KBBK|KRRK|KRRK-safe> <out.chain>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <unordered_map>
#include <deque>
using namespace std;
typedef uint64_t u64;

enum { Q = 0, R = 1, B = 2, N = 3 };
static u64 KADJ[64], NADJ[64], BETW[64][64];
static inline int fileOf(int s) { return s & 7; }
static inline int rankOf(int s) { return s >> 3; }
static inline u64 bit(int s) { return 1ULL << s; }

static void initTables() {
    for (int s = 0; s < 64; s++) {
        KADJ[s] = NADJ[s] = 0;
        for (int t = 0; t < 64; t++) {
            int df = abs(fileOf(s) - fileOf(t)), dr = abs(rankOf(s) - rankOf(t));
            if (s != t && df <= 1 && dr <= 1) KADJ[s] |= bit(t);
            if ((df == 1 && dr == 2) || (df == 2 && dr == 1)) NADJ[s] |= bit(t);
            BETW[s][t] = 0;
            int fs = fileOf(s), rs = rankOf(s), ft = fileOf(t), rt = rankOf(t);
            if (s == t) continue;
            if (fs == ft || rs == rt || df == dr) {
                int sf = (ft > fs) - (ft < fs), sr = (rt > rs) - (rt < rs);
                int f = fs + sf, r = rs + sr;
                while (f != ft || r != rt) { BETW[s][t] |= bit(r * 8 + f); f += sf; r += sr; }
            }
        }
    }
}
// does piece of type ty on p attack square t given occupancy occ (occ blocks)?
static inline bool attacks(int ty, int p, int t, u64 occ) {
    if (p == t) return false;
    int df = abs(fileOf(p) - fileOf(t)), dr = abs(rankOf(p) - rankOf(t));
    switch (ty) {
        case N: return (NADJ[p] >> t) & 1;
        case R: if (!(df == 0 || dr == 0)) return false; break;
        case B: if (df != dr) return false; break;
        case Q: if (!(df == 0 || dr == 0 || df == dr)) return false; break;
    }
    return (BETW[p][t] & occ) == 0;
}

struct Game {
    int np;        // number of white non-king pieces (1 or 2)
    int ty[2];
    bool ident;    // identical pair: stored a<b
    bool bishopColours; // KBBK: one on each colour
};
// position: wk, a, b (b=-1 if np==1), bk
struct Pos { int wk, p[2], bk; };

static inline u64 idxOf(const Game& g, const Pos& x) {
    if (g.np == 1) return ((u64)x.wk * 64 + x.p[0]) * 64 + x.bk;
    return (((u64)x.wk * 64 + x.p[0]) * 64 + x.p[1]) * 64 + x.bk;
}
static inline Pos decode(const Game& g, u64 i) {
    Pos x;
    x.bk = i & 63; i >>= 6;
    if (g.np == 2) { x.p[1] = i & 63; i >>= 6; } else x.p[1] = -1;
    x.p[0] = i & 63; i >>= 6;
    x.wk = (int)i;
    return x;
}
static inline void normalize(const Game& g, Pos& x) {
    if (g.np == 2 && g.ident && x.p[0] > x.p[1]) swap(x.p[0], x.p[1]);
}
static inline u64 occOf(const Game& g, const Pos& x) {
    u64 o = bit(x.wk) | bit(x.bk) | bit(x.p[0]);
    if (g.np == 2) o |= bit(x.p[1]);
    return o;
}
static bool blackInCheck(const Game& g, const Pos& x) {
    u64 occ = occOf(g, x);
    for (int k = 0; k < g.np; k++) if (attacks(g.ty[k], x.p[k], x.bk, occ)) return true;
    return false;
}
static bool basicLegal(const Game& g, const Pos& x) {
    // distinct squares, kings not adjacent
    int sq[4] = {x.wk, x.bk, x.p[0], g.np == 2 ? x.p[1] : -1};
    for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) if (sq[i] >= 0 && sq[i] == sq[j]) return false;
    if ((KADJ[x.wk] >> x.bk) & 1) return false;
    if (g.np == 2 && g.ident && x.p[0] > x.p[1]) return false;
    if (g.bishopColours) {
        int c0 = (fileOf(x.p[0]) + rankOf(x.p[0])) & 1, c1 = (fileOf(x.p[1]) + rankOf(x.p[1])) & 1;
        if (c0 == c1) return false;
    }
    return true;
}
static bool legalW(const Game& g, const Pos& x) { return basicLegal(g, x) && !blackInCheck(g, x); }
static bool legalB(const Game& g, const Pos& x) { return basicLegal(g, x); }

// White moves: results are Black-to-move positions (normalized). Also returns a move description.
struct WMove { Pos to; int piece; int from, dest; };
static void whiteMoves(const Game& g, const Pos& x, vector<WMove>& out) {
    out.clear();
    u64 occ = occOf(g, x);
    // king
    u64 km = KADJ[x.wk];
    while (km) {
        int t = __builtin_ctzll(km); km &= km - 1;
        if (occ & bit(t)) continue;
        if ((KADJ[x.bk] >> t) & 1) continue;
        Pos y = x; y.wk = t; normalize(g, y);
        out.push_back({y, -1, x.wk, t});
    }
    for (int k = 0; k < g.np; k++) {
        int p = x.p[k];
        if (g.ty[k] == N) {
            u64 m = NADJ[p] & ~occ;
            while (m) { int t = __builtin_ctzll(m); m &= m - 1; Pos y = x; y.p[k] = t; normalize(g, y); out.push_back({y, k, p, t}); }
            continue;
        }
        static const int DR[8][2] = {{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}};
        int d0 = (g.ty[k] == B) ? 4 : 0, d1 = (g.ty[k] == R) ? 4 : 8;
        for (int d = d0; d < d1; d++) {
            int f = fileOf(p), r = rankOf(p);
            while (true) {
                f += DR[d][0]; r += DR[d][1];
                if (f < 0 || f > 7 || r < 0 || r > 7) break;
                int t = r * 8 + f;
                if (occ & bit(t)) break;
                Pos y = x; y.p[k] = t; normalize(g, y);
                out.push_back({y, k, p, t});
            }
        }
    }
}
// Black moves from Black-to-move position. For each: either non-capture (result White-to-move in same game)
// or capture of piece k (result in reduced game: remaining piece).
struct BMove { Pos to; int captured; int dest; };
static void blackMoves(const Game& g, const Pos& x, vector<BMove>& out) {
    out.clear();
    u64 occ = occOf(g, x);
    u64 occNoK = occ & ~bit(x.bk);
    u64 km = KADJ[x.bk];
    while (km) {
        int t = __builtin_ctzll(km); km &= km - 1;
        if (t == x.wk || ((KADJ[x.wk] >> t) & 1)) continue;
        int cap = -1;
        for (int k = 0; k < g.np; k++) if (x.p[k] == t) cap = k;
        bool att = false;
        if (cap >= 0) {
            u64 o2 = occNoK; // the captured piece's square becomes occupied by the black king; irrelevant for attack on t itself
            for (int k = 0; k < g.np; k++) if (k != cap && attacks(g.ty[k], x.p[k], t, o2)) att = true;
        } else {
            for (int k = 0; k < g.np; k++) if (attacks(g.ty[k], x.p[k], t, occNoK)) att = true;
        }
        if (att) continue;
        Pos y = x; y.bk = t;
        if (cap >= 0) {
            Pos z; z.wk = x.wk; z.bk = t; z.p[0] = x.p[1 - cap]; z.p[1] = -1;
            out.push_back({z, cap, t});
        } else {
            out.push_back({y, -1, t});
        }
    }
}

static const uint8_t ILLEGAL = 253, DRAW = 254, UNK = 255;

struct Table {
    Game g;
    vector<uint8_t> W, Bt;
    Table* sub = nullptr; // KRK table for KRRK captures
};

template <class F> static void parFor(u64 n, F f) {
    int T = thread::hardware_concurrency(); if (T < 1) T = 1;
    vector<thread> th;
    atomic<u64> next(0);
    const u64 CH = 65536;
    for (int t = 0; t < T; t++) th.emplace_back([&]() {
        while (true) { u64 s = next.fetch_add(CH); if (s >= n) break; u64 e = min(n, s + CH); for (u64 i = s; i < e; i++) f(i); }
    });
    for (auto& t : th) t.join();
}

static void solveTable(Table& tb) {
    const Game& g = tb.g;
    u64 n = 1ULL << (6 * (g.np + 2));
    tb.W.assign(n, ILLEGAL); tb.Bt.assign(n, ILLEGAL);
    parFor(n, [&](u64 i) {
        Pos x = decode(g, i);
        if (!basicLegal(g, x)) return;
        if (legalW(g, x)) tb.W[i] = UNK;
        // Black to move
        vector<BMove> bm; blackMoves(g, x, bm);
        if (bm.empty()) { tb.Bt[i] = blackInCheck(g, x) ? 0 : DRAW; return; }
        bool drawCap = false;
        for (auto& m : bm) if (m.captured >= 0 && !tb.sub) drawCap = true;
        tb.Bt[i] = drawCap ? DRAW : UNK;
    });
    for (int d = 1; d < 250; d++) {
        atomic<long> chW(0), chB(0);
        parFor(n, [&](u64 i) {
            if (tb.W[i] != UNK) return;
            Pos x = decode(g, i);
            vector<WMove> wm; whiteMoves(g, x, wm);
            for (auto& m : wm) if (tb.Bt[idxOf(g, m.to)] == d - 1) { tb.W[i] = d; chW++; return; }
        });
        parFor(n, [&](u64 i) {
            if (tb.Bt[i] != UNK) return;
            Pos x = decode(g, i);
            vector<BMove> bm; blackMoves(g, x, bm);
            int mx = 0;
            for (auto& m : bm) {
                uint8_t v;
                if (m.captured >= 0) v = tb.sub->W[idxOf(tb.sub->g, m.to)];
                else v = tb.W[idxOf(g, m.to)];
                if (v > 250) return; // unknown or draw (draw W not final until end, so treat as unknown)
                mx = max(mx, (int)v);
            }
            tb.Bt[i] = mx; chB++;
        });
        if (chW == 0 && chB == 0 && d > 40) break;
    }
    for (u64 i = 0; i < n; i++) { if (tb.W[i] == UNK) tb.W[i] = DRAW; if (tb.Bt[i] == UNK) tb.Bt[i] = DRAW; }
}

// ---- symmetry ----
static int SYM[8][64];
static void initSym() {
    for (int s = 0; s < 64; s++) {
        int x = fileOf(s), y = rankOf(s);
        int c[8][2] = {{x,y},{7-x,y},{x,7-y},{7-x,7-y},{y,x},{7-y,x},{y,7-x},{7-y,7-x}};
        for (int k = 0; k < 8; k++) SYM[k][s] = c[k][1] * 8 + c[k][0];
    }
}
static u64 canon(const Game& g, const Pos& x) {
    u64 best = ~0ULL;
    for (int k = 0; k < 8; k++) {
        Pos y; y.wk = SYM[k][x.wk]; y.bk = SYM[k][x.bk]; y.p[0] = SYM[k][x.p[0]]; y.p[1] = g.np == 2 ? SYM[k][x.p[1]] : -1;
        normalize(g, y);
        best = min(best, idxOf(g, y));
    }
    return best;
}

static int sqOf(const char* s) { return (s[1] - '1') * 8 + (s[0] - 'a'); }

int main(int argc, char** argv) {
    if (argc < 3) { fprintf(stderr, "usage\n"); return 1; }
    initTables(); initSym();
    string run = argv[1];
    Table krk; krk.g = {1, {R, -1}, false, false};
    Table main;
    Pos start;
    bool safe = false, combined = false;
    if (run == "KQK") { main.g = {1, {Q, -1}, false, false}; start = {sqOf("a1"), {sqOf("b2"), -1}, sqOf("f5")}; }
    else if (run == "KRK") { main.g = krk.g; start = {sqOf("b1"), {sqOf("c2"), -1}, sqOf("d3")}; }
    else if (run == "KBNK") { main.g = {2, {B, N}, false, false}; start = {sqOf("b1"), {sqOf("g5"), sqOf("h1")}, sqOf("f3")}; }
    else if (run == "KBBK") { main.g = {2, {B, B}, true, true}; start = {sqOf("a1"), {sqOf("b4"), sqOf("d1")}, sqOf("c4")}; }
    else if (run == "KRRK" || run == "KRRK-safe") {
        main.g = {2, {R, R}, true, false}; start = {sqOf("a1"), {sqOf("b1"), sqOf("c1")}, sqOf("d4")};
        combined = true; safe = (run == "KRRK-safe");
    } else { fprintf(stderr, "bad run\n"); return 1; }
    normalize(main.g, start);
    if (combined) { solveTable(krk); main.sub = &krk; }
    solveTable(main);
    const Game& g = main.g;
    u64 n = main.W.size();
    // statistics
    long legal = 0, won = 0, atMax = 0; int mx = 0;
    for (u64 i = 0; i < n; i++) {
        if (main.W[i] == ILLEGAL) continue;
        legal++;
        if (main.W[i] <= 250) { won++; mx = max(mx, (int)main.W[i]); }
    }
    for (u64 i = 0; i < n; i++) if (main.W[i] == mx) atMax++;
    printf("%s: legal White starts %ld, won %ld, max DTM %d, starts at max %ld\n", run.c_str(), legal, won, mx, atMax);
    if (combined) {
        long l2 = 0, w2 = 0; int m2 = 0;
        for (u64 i = 0; i < krk.W.size(); i++) { if (krk.W[i] == ILLEGAL) continue; l2++; if (krk.W[i] <= 250) { w2++; m2 = max(m2, (int)krk.W[i]); } }
        printf("  sub KRK: legal %ld won %ld max %d\n", l2, w2, m2);
    }
    u64 s0 = idxOf(g, start);
    printf("start DTM %d, canonical label %llu\n", main.W[s0], (unsigned long long)canon(g, start));

    // ---- chain BFS over canonical White positions ----
    // key: (sub?1<<24:0) + canonical index
    const u64 SUBK = 1ULL << 24;
    unordered_map<u64, int> id; id.reserve(1 << 22);
    vector<u64> keys;
    auto getId = [&](u64 k) { auto it = id.find(k); if (it != id.end()) return it->second; int v = keys.size(); id[k] = v; keys.push_back(k); return v; };
    unordered_map<u64, int> blackSeen; blackSeen.reserve(1 << 22);
    getId(canon(g, start));
    FILE* out = fopen(argv[2], "wb");
    long wEdges = 0, bEdges = 0, singleRook = 0, noEligible = 0;
    vector<WMove> wm; vector<BMove> bm;
    int firstLegal = -1, firstElig = -1, maxR = 0;
    vector<pair<int,int>> row;
    for (size_t q = 0; q < keys.size(); q++) {
        u64 k = keys[q];
        bool isSub = k >= SUBK;
        const Table& T = isSub ? krk : main;
        const Game& G = T.g;
        Pos x = decode(G, k & (SUBK - 1));
        if (isSub) singleRook++;
        whiteMoves(G, x, wm);
        int nW = 0, mates = 0;
        row.clear();
        vector<pair<int,int>> local; // (target id, count) with weight 840/nR
        for (auto& m : wm) {
            uint8_t v = T.Bt[idxOf(G, m.to)];
            if (v > 250) continue; // draw (stalemate, capturable piece, or drawn)
            if (safe && !isSub) {
                blackMoves(G, m.to, bm);
                bool cap = false; for (auto& b : bm) if (b.captured >= 0) cap = true;
                if (cap) continue;
            }
            nW++;
            u64 bkey = (isSub ? SUBK : 0) + canon(G, m.to);
            if (v == 0) { mates++; blackSeen.emplace(bkey, 0); continue; }
            blackMoves(G, m.to, bm);
            vector<u64> tgt;
            for (auto& b : bm) {
                uint8_t w; u64 tk;
                if (b.captured >= 0) { w = krk.W[idxOf(krk.g, b.to)]; tk = SUBK + canon(krk.g, b.to); }
                else { w = T.W[idxOf(G, b.to)]; tk = (isSub ? SUBK : 0) + canon(G, b.to); }
                if (w == v) tgt.push_back(tk);
            }
            if (tgt.empty()) { fprintf(stderr, "no longest reply?!\n"); return 2; }
            int nR = tgt.size(); maxR = max(maxR, nR);
            if (840 % nR) { fprintf(stderr, "nR %d\n", nR); return 2; }
            blackSeen.emplace(bkey, nR);
            for (u64 tk : tgt) local.push_back({getId(tk), 840 / nR});
        }
        if (q == 0) { firstLegal = wm.size(); firstElig = nW; }
        if (nW == 0) { noEligible++; }
        wEdges += nW;
        // merge
        sort(local.begin(), local.end());
        for (auto& e : local) { if (!row.empty() && row.back().first == e.first) row.back().second += e.second; else row.push_back(e); }
        int32_t hdr[3] = {nW, mates, (int32_t)row.size()};
        fwrite(hdr, 4, 3, out);
        for (auto& e : row) { int32_t r2[2] = {e.first, e.second}; fwrite(r2, 4, 2, out); }
    }
    fclose(out);
    for (auto& kv : blackSeen) bEdges += kv.second;
    printf("first moves: legal %d eligible %d; reachable White %zu (single-rook %ld) Black %zu; edges W %ld B %ld; maxReplies %d; noEligible %ld\n",
           firstLegal, firstElig, keys.size(), singleRook, blackSeen.size(), wEdges, bEdges, maxR, noEligible);
    return 0;
}
