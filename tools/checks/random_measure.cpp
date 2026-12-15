// Build a complete DTM table and a witness for the random-play expectation.
// See decisions/random-measure.md for the model and the integer certificate.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using namespace std;

constexpr int absent = 64;

struct Position {
    int king, slider, knight, defender;
};

struct Study {
    string name;
    Position start;
    int iterations;
};

int file(int s) { return s % 8; }
int rank_of(int s) { return s / 8; }

int pack(Position p) {
    int code = p.king * 64 + p.slider;
    if (p.knight != absent) code = code * 64 + p.knight;
    return code * 64 + p.defender;
}

Position unpack(int code, bool has_knight) {
    int defender = code % 64;
    code /= 64;
    int knight = absent;
    if (has_knight) {
        knight = code % 64;
        code /= 64;
    }
    return {code / 64, code % 64, knight, defender};
}

bool adjacent(int a, int b) {
    return abs(file(a) - file(b)) <= 1 && abs(rank_of(a) - rank_of(b)) <= 1;
}

bool knight_attack(int a, int b) {
    return a != absent && abs(file(a) - file(b)) * abs(rank_of(a) - rank_of(b)) == 2;
}

int transform(int square, int kind) {
    if (square == absent) return absent;
    int x = file(square), y = rank_of(square);
    if (kind & 1) swap(x, y);
    if (kind & 2) x = 7 - x;
    if (kind & 4) y = 7 - y;
    return 8 * y + x;
}

// A ray ends at the first occupied square. For a Black king move the
// original defending square is vacant, and the destination may be a capture.
struct Moves {
    vector<int> kings[64], knights[64];
    vector<vector<int>> rays[64];

    explicit Moves(const string& name) {
        for (int a = 0; a < 64; ++a) {
            for (int b = 0; b < 64; ++b) {
                if (a != b && adjacent(a, b)) kings[a].push_back(b);
                if (knight_attack(a, b)) knights[a].push_back(b);
            }
            for (int step : {1, -1, 8, -8, 7, -7, 9, -9}) {
                bool diagonal = abs(step) == 7 || abs(step) == 9;
                if ((name == "KRK" && diagonal) || (name == "KBNK" && !diagonal)) continue;
                vector<int> ray;
                for (int b = a + step; b >= 0 && b < 64 && adjacent(b, b - step); b += step)
                    ray.push_back(b);
                rays[a].push_back(move(ray));
            }
        }
    }

    bool attacked(Position p, int target) const {
        if (adjacent(p.king, target) || knight_attack(p.knight, target)) return true;
        for (const auto& ray : rays[p.slider]) {
            for (int square : ray) {
                if (square == target) return true;
                if (square == p.king || square == p.knight) break;
            }
        }
        return false;
    }

    template<class Add>
    void white_moves(Position p, Add add) const {
        auto [k, s, n, d] = p;
        for (int t : kings[k])
            if (t != s && t != n && !adjacent(t, d)) add(Position{t, s, n, d});
        if (n != absent) {
            for (int t : knights[n])
                if (t != k && t != s && t != d) add(Position{k, s, t, d});
        }
        for (const auto& ray : rays[s]) {
            for (int t : ray) {
                if (t == k || t == n || t == d) break;
                add(Position{k, t, n, d});
            }
        }
    }
};

// Both the complete table and the reachable graph keep one edge per move,
// even when multiple moves reach the same symmetry class.
struct Graph {
    vector<int> labels, offset{0}, child;

    int size() const { return static_cast<int>(labels.size()); }
    void finish_row() { offset.push_back(static_cast<int>(child.size())); }

    void write(ostream& out) const {
        for (const auto* v : {&labels, &offset, &child}) {
            int length = static_cast<int>(v->size());
            out.write(reinterpret_cast<const char*>(&length), sizeof(length));
            out.write(reinterpret_cast<const char*>(v->data()), length * sizeof(int));
        }
    }
};

struct Table {
    Graph white, black;
    vector<int> white_dtm, black_dtm;
    int start;

    explicit Table(const Study& study) {
        bool has_knight = study.start.knight != absent;
        int count = has_knight ? 1 << 24 : 1 << 18;
        Moves moves(study.name);
        vector<int> white_index(count, -1), black_index(count, -1);
        vector<int> weights;
        // Enumerate with every legal Black-to-move placement. The smallest
        // label of its orbit has already been visited when a copy is seen.
        for (int id = 0; id < count; ++id) {
            auto p = unpack(id, has_knight);
            auto [k, s, n, d] = p;
            if (adjacent(k, d) || k == s || k == n || s == n || s == d || n == d) continue;
            int rep = id;
            for (int m = 1; m < 8; ++m) {
                rep = min(rep, pack({transform(k, m), transform(s, m),
                                     transform(n, m), transform(d, m)}));
            }
            if (rep == id) {
                black_index[id] = black.size();
                black.labels.push_back(id);
                if (!moves.attacked(p, d)) {
                    white_index[id] = white.size();
                    white.labels.push_back(id);
                    weights.push_back(0);
                }
            } else {
                white_index[id] = white_index[rep];
                black_index[id] = black_index[rep];
            }
            if (white_index[id] >= 0) ++weights[white_index[id]];
        }
        start = white_index.at(pack(study.start));
        assert(start >= 0);
        white_dtm.assign(white.size(), -1);
        black_dtm.assign(black.size(), -1);
        for (int label : white.labels) {
            moves.white_moves(unpack(label, has_knight), [&](Position next) {
                int target = black_index[pack(next)];
                assert(target >= 0);
                white.child.push_back(target);
            });
            white.finish_row();
        }
        for (int i = 0; i < black.size(); ++i) {
            Position p = unpack(black.labels[i], has_knight);
            bool capture = false;
            for (int t : moves.kings[p.defender]) {
                if (moves.attacked(p, t)) continue;
                if (t == p.slider || t == p.knight) {
                    capture = true;
                    continue;
                }
                int target = white_index[pack({p.king, p.slider, p.knight, t})];
                assert(target >= 0);
                black.child.push_back(target);
            }
            black.finish_row();
            if (capture) black_dtm[i] = -2; // Black can draw by taking a piece.
            else if (black.offset[i] == black.offset[i+1])
                black_dtm[i] = moves.attacked(p, p.defender) ? 0 : -2;
        }
        solve_dtm(weights);
    }

    void solve_dtm(const vector<int>& weights) {
        // Black nodes count further White moves. A White win needs one
        // winning successor. A Black loss needs every successor to be won.
        int maximum = 0;
        for (int depth = 1; ; ++depth) {
            int added = 0;
            for (int i = 0; i < white.size(); ++i) {
                if (white_dtm[i] >= 0) continue;
                for (int j = white.offset[i]; j < white.offset[i+1]; ++j) {
                    if (black_dtm[white.child[j]] == depth - 1) {
                        white_dtm[i] = depth;
                        ++added;
                        break;
                    }
                }
            }
            if (!added) break;
            maximum = depth;
            for (int i = 0; i < black.size(); ++i) {
                if (black_dtm[i] != -1) continue;
                auto first = black.child.begin() + black.offset[i];
                auto last = black.child.begin() + black.offset[i+1];
                if (all_of(first, last, [&](int next) { return white_dtm[next] > 0; }))
                    black_dtm[i] = depth;
            }
        }
        int legal = 0, wins = 0, deepest = 0;
        for (int i = 0; i < white.size(); ++i) {
            legal += weights[i];
            if (white_dtm[i] > 0) wins += weights[i];
            if (white_dtm[i] == maximum) deepest += weights[i];
        }
        assert(white_dtm[start] == maximum);
        cout << "Legal White starts " << legal << ", wins " << wins
             << ", maximum DTM " << maximum << ", starts at maximum " << deepest << '\n';
        cout << "Start label " << white.labels[start] << ", legal first moves "
             << white.offset[start+1] - white.offset[start] << '\n';
    }

    // Keep winning White moves and longest Black defences. Traverse from
    // the specified start, then number the retained rows in label order.
    void restrict_to_play() {
        vector<int> w(white.size(), -1), b(black.size(), -1);
        vector<int> queue{start};
        w[start] = 0;
        for (size_t i = 0; i < queue.size(); ++i) {
            int s = queue[i];
            for (int j = white.offset[s]; j < white.offset[s+1]; ++j) {
                int t = white.child[j];
                if (black_dtm[t] < 0 || b[t] >= 0) continue;
                b[t] = 0;
                for (int l = black.offset[t]; l < black.offset[t+1]; ++l) {
                    int u = black.child[l];
                    if (white_dtm[u] == black_dtm[t] && w[u] < 0) {
                        w[u] = 0;
                        queue.push_back(u);
                    }
                }
            }
        }
        int count = 0;
        for (int& index : w) if (index == 0) index = count++;
        count = 0;
        for (int& index : b) if (index == 0) index = count++;
        Graph selected_white, selected_black;
        for (int i = 0; i < white.size(); ++i) {
            if (w[i] < 0) continue;
            selected_white.labels.push_back(white.labels[i]);
            for (int j = white.offset[i]; j < white.offset[i+1]; ++j) {
                int t = white.child[j];
                if (black_dtm[t] >= 0) selected_white.child.push_back(b[t]);
            }
            selected_white.finish_row();
            assert(selected_white.offset.back() > selected_white.offset[w[i]]);
        }
        for (int i = 0; i < black.size(); ++i) {
            if (b[i] < 0) continue;
            selected_black.labels.push_back(black.labels[i]);
            for (int j = black.offset[i]; j < black.offset[i+1]; ++j) {
                int u = black.child[j];
                if (white_dtm[u] == black_dtm[i]) selected_black.child.push_back(w[u]);
            }
            selected_black.finish_row();
            assert((selected_black.offset.back() == selected_black.offset[b[i]]) == (black_dtm[i] == 0));
        }
        start = w[start];
        white = move(selected_white);
        black = move(selected_black);
        cout << "Winning first moves " << white.offset[start+1] - white.offset[start]
             << ", reachable classes (White / Black) " << white.size() << " / " << black.size()
             << ", edges " << white.child.size() << " / " << black.child.size() << endl;
    }
};

// The search for a witness uses four base-2^57 digits, most significant
// first. With <= 35 moves per row, each digit sum and division fits in
// uint64_t. Python checks the resulting witness without any rounding.
using Word = uint64_t;
using Value = array<Word, 4>;
constexpr int bits = 57;
constexpr Word mask = (Word(1) << bits) - 1;
constexpr Value scale{Word(1) << 53, 0, 0, 0}; // 2^224

Value subtract(const Value& a, const Value& b) {
    Value result;
    Word borrow = 0;
    for (int i = 3; i >= 0; --i) {
        Word digit = a[i] - b[i] - borrow;
        result[i] = digit & mask;
        borrow = digit >> 63;
    }
    return result;
}

Value average(const Graph& graph, int row, const vector<Value>& values) {
    int first = graph.offset[row], end = graph.offset[row+1];
    Word count = end - first;
    if (count == 0) return scale; // mate
    if (count == 1) return values[graph.child[first]];
    Value sum{};
    for (int j = first; j < end; ++j) {
        const auto& next = values[graph.child[j]];
        for (int k = 0; k < 4; ++k) sum[k] += next[k];
    }
    for (int k = 3; k > 0; --k) {
        sum[k-1] += sum[k] >> bits;
        sum[k] &= mask;
    }
    Word remainder = 0;
    for (int k = 0; k < 4; ++k) {
        Word dividend = (remainder << bits) + sum[k];
        sum[k] = dividend / count;
        remainder = dividend % count;
    }
    return sum;
}

void write_witness(const Table& table, int iterations, ostream& out) {
    const auto& white = table.white;
    const auto& black = table.black;
    vector<Value> h(white.size()), replies(black.size()), next(white.size());
    for (int step = 1; step <= iterations; ++step) {
        #pragma omp parallel for schedule(static)
        for (int i = 0; i < black.size(); ++i) replies[i] = average(black, i, h);
        Value smallest = scale;
        #pragma omp parallel
        {
            Value local = scale;
            #pragma omp for schedule(static) nowait
            for (int i = 0; i < white.size(); ++i) {
                next[i] = average(white, i, replies);
                local = min(local, next[i]);
            }
            #pragma omp critical
            smallest = min(smallest, local);
        }
        #pragma omp parallel for schedule(static)
        for (int i = 0; i < white.size(); ++i) h[i] = subtract(next[i], smallest);
        if (step % 500 == 0) cerr << "Completed " << step << " updates\n";
    }
    out.write(reinterpret_cast<const char*>(h.data()), sizeof(Value) * h.size());
}
} // namespace

int main(int argc, char** argv) {
    static_assert(sizeof(int) == 4 && sizeof(Value) == 32);
    if (argc != 3) throw runtime_error("Usage: random-measure KQK|KRK|KBNK output.bin");
    // Square numbers start at a1 = 0. The slider is the queen, rook or bishop.
    const Study studies[] = {
        {"KQK", {0, 9, absent, 37}, 1099},
        {"KRK", {1, 10, absent, 19}, 1099},
        {"KBNK", {1, 38, 7, 21}, 4749},
    };
    for (const auto& study : studies) {
        if (study.name != argv[1]) continue;
        cout << study.name << ", witness updates " << study.iterations << endl;
        Table table(study);
        table.restrict_to_play();
        ofstream out(argv[2], ios::binary);
        out.exceptions(ios::badbit | ios::failbit);
        out.write(reinterpret_cast<const char*>(&table.start), sizeof(int));
        table.white.write(out);
        table.black.write(out);
        write_witness(table, study.iterations, out);
        out.close();
        return 0;
    }
    throw runtime_error("Unknown endgame");
}
