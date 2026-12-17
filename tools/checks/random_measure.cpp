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
constexpr int single_rook_tag = 1 << 24;

struct Position {
    int king, slider, second, defender;
};

struct Study {
    string name;
    Position start;
    int iterations;

    bool two_rooks() const { return name == "KRRK" || name == "KRRK-safe"; }
    bool paired() const { return name == "KBBK" || two_rooks(); }
};

int file(int s) { return s % 8; }
int rank_of(int s) { return s / 8; }

int pack(Position p) {
    int code = p.king * 64 + p.slider;
    if (p.second != absent) code = code * 64 + p.second;
    return code * 64 + p.defender;
}

Position unpack(int code, bool has_second) {
    int defender = code % 64;
    code /= 64;
    int second = absent;
    if (has_second) {
        second = code % 64;
        code /= 64;
    }
    return {code / 64, code % 64, second, defender};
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

    bool paired;

    explicit Moves(const Study& study) : paired(study.paired()) {
        const bool rook = study.name == "KRK" || study.two_rooks();
        const bool bishop = study.name == "KBNK" || study.name == "KBBK";
        for (int a = 0; a < 64; ++a) {
            for (int b = 0; b < 64; ++b) {
                if (a != b && adjacent(a, b)) kings[a].push_back(b);
                if (knight_attack(a, b)) knights[a].push_back(b);
            }
            for (int step : {1, -1, 8, -8, 7, -7, 9, -9}) {
                bool diagonal = abs(step) == 7 || abs(step) == 9;
                if ((rook && diagonal) || (bishop && !diagonal)) continue;
                vector<int> ray;
                for (int b = a + step; b >= 0 && b < 64 && adjacent(b, b - step); b += step)
                    ray.push_back(b);
                rays[a].push_back(move(ray));
            }
        }
    }

    bool slider_attacks(Position p, int target) const {
        for (const auto& ray : rays[p.slider]) {
            for (int square : ray) {
                if (square == target) return true;
                if (square == p.king || square == p.second) break;
            }
        }
        return false;
    }

    bool attacked(Position p, int target) const {
        if (adjacent(p.king, target) || slider_attacks(p, target)) return true;
        if (!paired) return knight_attack(p.second, target);
        swap(p.slider, p.second);
        return slider_attacks(p, target);
    }

    template<class Add>
    void white_moves(Position p, Add add) const {
        auto [k, s, n, d] = p;
        for (int t : kings[k])
            if (t != s && t != n && !adjacent(t, d)) add(Position{t, s, n, d});
        if (!paired && n != absent) {
            for (int t : knights[n])
                if (t != k && t != s && t != d) add(Position{k, s, t, d});
        }
        for (const auto& ray : rays[s]) {
            for (int t : ray) {
                if (t == k || t == n || t == d) break;
                add(Position{k, t, n, d});
            }
        }
        if (paired) {
            for (const auto& ray : rays[n]) {
                for (int t : ray) {
                    if (t == k || t == s || t == d) break;
                    add(Position{k, s, t, d});
                }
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

    int first_start = 0;
    vector<int> weights;

    const bool fold_symmetries;

    explicit Table(const Study& study, bool fold = true) : fold_symmetries(fold) {
        // A KRRK capture changes the material. Include the complete KRK
        // graph first, so a capture points to its actual White position.
        vector<int> rook_index;
        if (study.two_rooks()) {
            rook_index = append_material({"KRK", {1, 10, absent, 19}, 0}, {});
            first_start = white.size();
            // Distinguish three-piece labels in the combined graph.
            for (int& id : white.labels) id += single_rook_tag;
            for (int& id : black.labels) id += single_rook_tag;
        }
        auto index = append_material(study, rook_index);
        start = index.at(pack(study.start));
        assert(start >= first_start);
        solve_dtm();
        // Filter offers only after DTM is fixed: Black uses the same
        // ordinary tablebase in both two-rook experiments.
        if (study.name == "KRRK-safe") {
            for (int i = 0; i < black.size(); ++i) {
                if (black.labels[i] >= single_rook_tag) continue;
                for (int j = black.offset[i]; j < black.offset[i+1]; ++j) {
                    if (black.child[j] < first_start) black_dtm[i] = -2;
                }
            }
        }
    }

    vector<int> append_material(const Study& study, const vector<int>& rook_index) {
        const bool has_second = study.start.second != absent;
        int count = has_second ? 1 << 24 : 1 << 18;
        Moves moves(study);
        vector<int> white_index(count, -1), black_index(count, -1);
        const int first_white = white.size(), first_black = black.size();
        auto label = [&](Position p) {
            if (moves.paired && p.slider > p.second) swap(p.slider, p.second);
            return pack(p);
        };
        // Sort identical pieces before taking the minimum over symmetries.
        // Count each real placement once, including those fixed by a symmetry.
        for (int id = 0; id < count; ++id) {
            auto p = unpack(id, has_second);
            auto [k, s, n, d] = p;
            if (adjacent(k, d) || k == s || k == n || s == n || s == d || n == d) continue;
            if (moves.paired && s > n) continue;
            if (study.name == "KBBK" && (file(s) + rank_of(s)) % 2 == (file(n) + rank_of(n)) % 2)
                continue;
            int rep = id;
            for (int m = 1; fold_symmetries && m < 8; ++m) {
                rep = min(rep, label({transform(k, m), transform(s, m),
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
        white_dtm.resize(white.size(), -1);
        black_dtm.resize(black.size(), -1);
        for (int i = first_white; i < white.size(); ++i) {
            moves.white_moves(unpack(white.labels[i], has_second), [&](Position next) {
                int target = black_index[label(next)];
                assert(target >= 0);
                white.child.push_back(target);
            });
            white.finish_row();
        }
        for (int i = first_black; i < black.size(); ++i) {
            Position p = unpack(black.labels[i], has_second);
            bool excluded = false;
            for (int t : moves.kings[p.defender]) {
                if (moves.attacked(p, t)) continue;
                int target;
                if (t == p.slider || t == p.second) {
                    if (rook_index.empty()) {
                        // One bishop, one knight or a bare king can no longer mate.
                        excluded = true;
                        continue;
                    }
                    int survivor = t == p.slider ? p.second : p.slider;
                    target = rook_index[pack({p.king, survivor, absent, t})];
                } else {
                    target = white_index[pack({p.king, p.slider, p.second, t})];
                }
                assert(target >= 0);
                black.child.push_back(target);
            }
            black.finish_row();
            if (excluded) black_dtm[i] = -2;
            else if (black.offset[i] == black.offset[i+1])
                black_dtm[i] = moves.attacked(p, p.defender) ? 0 : -2;
        }
        return white_index;
    }

    void solve_dtm() {
        // Black nodes count further White moves. A White win needs one
        // winning successor. A Black loss needs every successor to be won.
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
            for (int i = 0; i < black.size(); ++i) {
                if (black_dtm[i] != -1) continue;
                auto first = black.child.begin() + black.offset[i];
                auto last = black.child.begin() + black.offset[i+1];
                if (all_of(first, last, [&](int next) { return white_dtm[next] > 0; }))
                    black_dtm[i] = depth;
            }
        }
        int maximum = *max_element(white_dtm.begin() + first_start, white_dtm.end());
        int legal = 0, wins = 0, deepest = 0;
        for (int i = first_start; i < white.size(); ++i) {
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

    // Keep winning White moves and longest Black defences from this start.
    void mark_reachable(vector<int>& w, vector<int>& b) const {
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
    }

    void count_mates() const {
        vector<int> w(white.size(), -1), b(black.size(), -1);
        mark_reachable(w, b);
        cout << "Reachable White / Black " << count(w.begin(), w.end(), 0)
             << " / " << count(b.begin(), b.end(), 0) << '\n';
        // A static mate diagram need not admit a legal last move. Mark
        // targets of all legal White moves separately from this start.
        vector<bool> has_previous(black.size());
        for (int t : white.child) has_previous[t] = true;
        struct Counts {
            int diagrams = 0, possible = 0, reached = 0;

            void print() const {
                cout << "Checkmates (static / after a legal White move / reachable) "
                     << diagrams << " / " << possible << " / " << reached << endl;
            }
        };
        Counts initial, after_capture;
        for (int t = 0; t < black.size(); ++t) {
            if (black_dtm[t] != 0) continue;
            Counts& mates = black.labels[t] >= single_rook_tag ? after_capture : initial;
            ++mates.diagrams;
            if (has_previous[t]) ++mates.possible;
            if (b[t] == 0) {
                assert(has_previous[t]);
                ++mates.reached;
            }
        }
        if (first_start) cout << "Two rooks: ";
        initial.print();
        if (first_start) {
            cout << "One rook: ";
            after_capture.print();
            cout << "Total reachable checkmates " << initial.reached + after_capture.reached << endl;
        }
    }

    void restrict_to_play() {
        vector<int> w(white.size(), -1), b(black.size(), -1);
        mark_reachable(w, b);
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
        if (first_start > 0) {
            auto single = count_if(white.labels.begin(), white.labels.end(),
                                   [](int id) { return id >= single_rook_tag; });
            cout << "Reachable single-rook White classes " << single << '\n';
        }
        cout << "Winning first moves " << white.offset[start+1] - white.offset[start]
             << ", reachable classes (White / Black) " << white.size() << " / " << black.size()
             << ", edges " << white.child.size() << " / " << black.child.size() << endl;
    }
};

// The search for a witness uses four base-2^57 digits, most significant
// first. With <= 36 moves per row, each digit sum and division fits in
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
    if (argc != 3) throw runtime_error("Usage: random-measure KQK|KRK|KBNK|KBBK|KRRK|KRRK-safe output.bin|--mates");
    // Square numbers start at a1 = 0. The slider is the queen, rook or bishop.
    const Study studies[] = {
        {"KQK", {0, 9, absent, 37}, 1099},
        {"KRK", {1, 10, absent, 19}, 1099},
        {"KBNK", {1, 38, 7, 21}, 4749},
        {"KBBK", {0, 3, 25, 26}, 3500},
        {"KRRK", {0, 1, 2, 27}, 2800},
        {"KRRK-safe", {0, 1, 2, 27}, 2400},
    };
    for (const auto& study : studies) {
        if (study.name != argv[1]) continue;
        if (string(argv[2]) == "--mates") {
            // A single start need not reach every orientation of a class.
            for (bool fold : {true, false}) {
                cout << study.name << (fold ? " symmetry classes" : " distinct boards") << endl;
                Table(study, fold).count_mates();
            }
            return 0;
        }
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
