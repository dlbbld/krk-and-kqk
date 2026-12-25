/* Measures the two versions of the bishop-only start ("The two rules" and "The five rules with our
 * king in mind") on every counted start. Written from the text FINAL.md alone; quoted sentences are
 * from that text.
 *
 *   cc -O2 -Wall rebuild_final.c -o rebuild_final
 *   ./rebuild_final [square of our king ...]          (default: all 64 squares)
 *
 * Only bishops move, so our king's square is fixed for a whole game. Bishop 0 is the dark-squared
 * one, bishop 1 the light-squared one; both slide until they meet a piece. Squares are 0 = a1 ... 63 = h8.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t Set; /* a set of squares */
#define BIT(s) ((Set)1 << (s))
#define EACH(s, set) for (Set s##_ = (set); s##_ && (s = __builtin_ctzll(s##_), 1); s##_ &= s##_ - 1)
#define SQ(name) ((name)[0] - 'a' + 8 * ((name)[1] - '1'))
#define FILE_OF(s) ((s) & 7)
#define RANK_OF(s) ((s) >> 3)

static Set next_to[64];     /* the squares one king step away */
static Set between[64][64]; /* the squares strictly between two squares of one diagonal */
static Set diagonals[64];   /* all other squares on the diagonals of a square */
static Set colour[2];       /* the dark squares and the light squares */
static Set long_diagonal[2];
static Set beside[2][2];    /* "a3-f8 and c1-h6 beside a1-h8, a6-f1 and c8-h3 beside a8-h1" */
static Set centre;          /* "The four squares d4, e4, d5 and e5." */

static int our_king;

typedef struct { int bishop[2], black; } Position;
typedef struct { Set to[2]; } Moves; /* for each bishop the squares it may go to */

static int position_index(Position p) { return p.bishop[0] << 12 | p.bishop[1] << 6 | p.black; }

/* ---------------------------------------------------------------- geometry */

/* four times the squared straight-line distance; the middle of the board is (7, 7) in half squares */
static int distance(int a, int b)
{
    int f = FILE_OF(a) - FILE_OF(b), r = RANK_OF(a) - RANK_OF(b);
    return 4 * (f * f + r * r);
}
static int distance_to_middle(int s)
{
    int f = 2 * FILE_OF(s) - 7, r = 2 * RANK_OF(s) - 7;
    return f * f + r * r;
}

static void make_tables(void)
{
    for (int a = 0; a < 64; a++) {
        int fa = FILE_OF(a), ra = RANK_OF(a);
        colour[(fa + ra) & 1] |= BIT(a);
        if (fa == ra) long_diagonal[0] |= BIT(a);
        if (fa + ra == 7) long_diagonal[1] |= BIT(a);
        if (ra - fa == 2) beside[0][0] |= BIT(a);
        if (fa - ra == 2) beside[0][1] |= BIT(a);
        if (fa + ra == 5) beside[1][0] |= BIT(a);
        if (fa + ra == 9) beside[1][1] |= BIT(a);
        for (int b = 0; b < 64; b++) {
            int f = FILE_OF(b) - fa, r = RANK_OF(b) - ra;
            if (a != b && abs(f) <= 1 && abs(r) <= 1) next_to[a] |= BIT(b);
            if (a == b || abs(f) != abs(r)) continue;
            diagonals[a] |= BIT(b);
            for (int i = 1; i < abs(f); i++)
                between[a][b] |= BIT(a + i * ((f > 0 ? 1 : -1) + (r > 0 ? 8 : -8)));
        }
    }
    centre = BIT(SQ("d4")) | BIT(SQ("e4")) | BIT(SQ("d5")) | BIT(SQ("e5"));
}

/* can a bishop on a go to (or attack) b when the squares in `occupied` are taken? */
static int bishop_reaches(int a, int b, Set occupied)
{
    return (diagonals[a] & BIT(b)) && !(between[a][b] & occupied);
}

/* ---------------------------------------------------------------- the rules of chess */

static int in_check(Position p)
{
    Set occupied = BIT(our_king) | BIT(p.bishop[0]) | BIT(p.bishop[1]);
    return bishop_reaches(p.bishop[0], p.black, occupied) || bishop_reaches(p.bishop[1], p.black, occupied);
}

/* "four different squares, the kings not next to each other, Black's king not attacked by a bishop" */
static int legal(Position p)
{
    if (p.bishop[0] == our_king || p.bishop[1] == our_king || p.black == our_king) return 0;
    if (p.bishop[0] == p.black || p.bishop[1] == p.black) return 0;
    return !(next_to[our_king] & BIT(p.black)) && !in_check(p);
}

/* the legal moves of the black king, captures included */
static Set black_moves(Position p)
{
    Set moves = 0;
    int to;
    EACH(to, next_to[p.black] & ~next_to[our_king] & ~BIT(our_king)) {
        Set occupied = (BIT(our_king) | BIT(p.bishop[0]) | BIT(p.bishop[1])) & ~BIT(to);
        int attacked = 0;
        for (int i = 0; i < 2; i++)
            attacked |= p.bishop[i] != to && bishop_reaches(p.bishop[i], to, occupied);
        if (!attacked) moves |= BIT(to);
    }
    return moves;
}

static Set bishop_moves(Position p, int i)
{
    Set occupied = BIT(our_king) | BIT(p.black) | BIT(p.bishop[1 - i]), moves = 0;
    int to;
    EACH(to, diagonals[p.bishop[i]] & ~occupied)
        if (bishop_reaches(p.bishop[i], to, occupied)) moves |= BIT(to);
    return moves;
}

/* "after a safe move Black can take neither bishop and is not stalemated" */
static int is_safe(Position after)
{
    Set replies = black_moves(after);
    if (replies & (BIT(after.bishop[0]) | BIT(after.bishop[1]))) return 0;
    return replies || in_check(after);
}

static Moves legal_moves(Position p) { return (Moves){{bishop_moves(p, 0), bishop_moves(p, 1)}}; }

static Moves safe_moves(Position p)
{
    Moves m = {{0, 0}};
    for (int i = 0, to; i < 2; i++)
        EACH(to, bishop_moves(p, i)) {
            Position after = p;
            after.bishop[i] = to;
            if (is_safe(after)) m.to[i] |= BIT(to);
        }
    return m;
}

/* ---------------------------------------------------------------- aim and starts */

/* "The far pair is correct for every square of Black's triangle. The near pair is correct only when
 * Black stands on one of the six squares. If Black stands on a long diagonal, no pair is correct." */
static int correct_pair_stands(Position p)
{
    static const struct { const char *far[2], *near[2], *six[6]; } triangle[4] = {
        {{"d4", "e4"}, {"d5", "e5"}, {"d7", "e7", "c8", "d8", "e8", "f8"}}, /* rank 8 */
        {{"d4", "d5"}, {"e4", "e5"}, {"g4", "g5", "h3", "h4", "h5", "h6"}}, /* file h */
        {{"d5", "e5"}, {"d4", "e4"}, {"d2", "e2", "c1", "d1", "e1", "f1"}}, /* rank 1 */
        {{"e4", "e5"}, {"d4", "d5"}, {"b4", "b5", "a3", "a4", "a5", "a6"}}, /* file a */
    };
    int f = FILE_OF(p.black), r = RANK_OF(p.black);
    if (f == r || f + r == 7) return 0;
    int t = r > f ? (f + r > 7 ? 0 : 3) : (f + r > 7 ? 1 : 2);
    Set stand = BIT(p.bishop[0]) | BIT(p.bishop[1]);
    if (stand == (BIT(SQ(triangle[t].far[0])) | BIT(SQ(triangle[t].far[1])))) return 1;
    if (stand != (BIT(SQ(triangle[t].near[0])) | BIT(SQ(triangle[t].near[1])))) return 0;
    for (int i = 0; i < 6; i++)
        if (SQ(triangle[t].six[i]) == p.black) return 1;
    return 0;
}

static int turned(int s, int way) /* the eight ways to turn and reflect the board */
{
    int f = FILE_OF(s), r = RANK_OF(s);
    if (way & 1) f = 7 - f;
    if (way & 2) r = 7 - r;
    return way & 4 ? 8 * f + r : 8 * r + f;
}

enum { COUNTS, DRAWN, SPECIAL_FINISH };

/* "Leave out these positions, each of them turned and reflected in all ways" */
static int kind_of_start(Position p)
{
    for (int way = 0; way < 8; way++)
        for (int i = 0; i < 2; i++) {
            int black = turned(p.black, way), king = turned(our_king, way);
            int one = turned(p.bishop[i], way), other = turned(p.bishop[1 - i], way);
            /* "Black a1, our king c1 or c2, one bishop a2, the other bishop on any legal square." */
            if (black == SQ("a1") && (king == SQ("c1") || king == SQ("c2")) && one == SQ("a2")) return DRAWN;
            /* "Black b1, our king c3, d1 or d2, one bishop a1, the other on the diagonal b3-g8" */
            if (black == SQ("b1") && (king == SQ("c3") || king == SQ("d1") || king == SQ("d2")) &&
                one == SQ("a1") && RANK_OF(other) - FILE_OF(other) == 1 && other >= SQ("b3")) return DRAWN;
            /* "Black a2, our king a4 or b4, one bishop b2, the other on c2, d3, e4, f5, g6 or h7." */
            if (black == SQ("a2") && (king == SQ("a4") || king == SQ("b4")) && one == SQ("b2") &&
                FILE_OF(other) - RANK_OF(other) == 1 && other >= SQ("c2")) return SPECIAL_FINISH;
        }
    return COUNTS;
}

/* ---------------------------------------------------------------- the words of the rules */

/* "The end of a bishop's long diagonal that is farther from Black. If both ends are equally far, both
 * count: ... take the one nearest to either end." Returns the squares of `from` nearest to it. */
static Set nearest_to_far_corner(Set from, int i, int black)
{
    static const char *ends[2][2] = {{"a1", "h8"}, {"a8", "h1"}};
    int a = SQ(ends[i][0]), b = SQ(ends[i][1]), best = 1 << 30, s;
    int a_counts = distance(a, black) >= distance(b, black), b_counts = distance(b, black) >= distance(a, black);
    Set nearest = 0;
    EACH(s, from) {
        int d = 1 << 29;
        if (a_counts) d = distance(s, a);
        if (b_counts && distance(s, b) < d) d = distance(s, b);
        if (d < best) best = d, nearest = 0;
        if (d == best) nearest |= BIT(s);
    }
    return nearest;
}

static Set nearest_to_middle(Set from)
{
    int best = 1 << 30, s;
    Set nearest = 0;
    EACH(s, from) {
        int d = distance_to_middle(s);
        if (d < best) best = d, nearest = 0;
        if (d == best) nearest |= BIT(s);
    }
    return nearest;
}

/* "a bishop that is off its long diagonal, or next to Black" ("even if our king guards the bishop") */
static int off_or_next_to_black(Position p, int i)
{
    return !(long_diagonal[i] & BIT(p.bishop[i])) || (next_to[p.black] & BIT(p.bishop[i]));
}

/* "A bishop on its long diagonal is shut in if it cannot get to any central square along that diagonal
 * because our king stands in the way or on that square. A bishop in the centre is never shut in.
 * Black's king does not matter here." */
static int shut_in(int bishop, int i)
{
    int c;
    if (!(long_diagonal[i] & BIT(bishop)) || (centre & BIT(bishop))) return 0;
    EACH(c, centre & long_diagonal[i])
        if (c != our_king && !(between[bishop][c] & BIT(our_king))) return 0;
    return 1;
}

static int any(Moves m) { return m.to[0] || m.to[1]; }

/* ---------------------------------------------------------------- the two rules */

/* "Go to the far corner. Take a bishop that is off its long diagonal, or next to Black; if both are,
 * either one. Move it as near to its far corner as possible: on its long diagonal if it can get there,
 * otherwise on a diagonal beside it, otherwise anywhere." */
static Moves go_to_the_far_corner(Position p, Moves safe)
{
    Moves m = {{0, 0}};
    for (int i = 0; i < 2; i++) {
        if (!off_or_next_to_black(p, i)) continue;
        Set squares = safe.to[i] & long_diagonal[i];
        if (!squares) squares = safe.to[i] & (beside[i][0] | beside[i][1]);
        if (!squares) squares = safe.to[i];
        m.to[i] = nearest_to_far_corner(squares, i, p.black);
    }
    return m;
}

/* "Occupy the centre. Move a bishop to a central square: of all the central squares the two bishops can
 * get to, the one farthest from Black." */
static Moves occupy_the_centre(Position p, Moves safe)
{
    Moves m = {{0, 0}};
    int farthest = -1;
    for (int i = 0, s; i < 2; i++)
        EACH(s, safe.to[i] & centre) {
            int d = distance(s, p.black);
            if (d > farthest) farthest = d, m = (Moves){{0, 0}};
            if (d == farthest) m.to[i] |= BIT(s);
        }
    return m;
}

/* "Then use the first rule that gives a safe move. If it gives several, any of them will do." */
static Moves two_rules(Position p, int *rule)
{
    Moves safe = safe_moves(p), m;
    if (*rule = 1, any(m = go_to_the_far_corner(p, safe))) return m;
    if (*rule = 2, any(m = occupy_the_centre(p, safe))) return m;
    *rule = 0;
    return m;
}

/* ---------------------------------------------------------------- the five rules */

/* "Free a shut-in bishop. Move a bishop that is shut in as near to the middle of the board as possible." */
static Moves free_a_shut_in_bishop(Position p, Moves safe)
{
    Moves m = {{0, 0}};
    for (int i = 0; i < 2; i++)
        if (shut_in(p.bishop[i], i)) m.to[i] = nearest_to_middle(safe.to[i]);
    return m;
}

/* "Long diagonal. Move a bishop that is off its long diagonal, or next to Black, to its long diagonal,
 * but not to a square where it is shut in." */
static int fits_long_diagonal(Position p, int i, int to)
{
    (void)p;
    return (long_diagonal[i] & BIT(to)) && !shut_in(to, i);
}

/* "Beside it. Move such a bishop to a diagonal beside its long diagonal, if our king does not stand on
 * that diagonal and the bishop could go on from there to its long diagonal with its next move without
 * being shut in there. (The square it would go on to must be empty. It does not matter whether Black
 * guards it.)" */
static int fits_beside_it(Position p, int i, int to)
{
    int on, side = beside[i][0] & BIT(to) ? 0 : 1;
    if (!(beside[i][side] & BIT(to)) || (beside[i][side] & BIT(our_king))) return 0;
    Set occupied = BIT(our_king) | BIT(p.black) | BIT(p.bishop[1 - i]);
    EACH(on, long_diagonal[i] & ~occupied)
        if (bishop_reaches(to, on, occupied) && !shut_in(on, i)) return 1;
    return 0;
}

/* "Anywhere. Move such a bishop to any square." */
static int fits_anywhere(Position p, int i, int to) { (void)p, (void)i, (void)to; return 1; }

/* "In rules 2, 3 and 4 the bishop goes as near to its far corner as possible. If a rule fits both
 * bishops, either may go first." */
static Moves rule_2_3_or_4(Position p, Moves safe, int (*fits)(Position, int, int))
{
    Moves m = {{0, 0}};
    for (int i = 0, to; i < 2; i++) {
        Set squares = 0;
        if (off_or_next_to_black(p, i))
            EACH(to, safe.to[i])
                if (fits(p, i, to)) squares |= BIT(to);
        m.to[i] = nearest_to_far_corner(squares, i, p.black);
    }
    return m;
}

static Moves five_rules(Position p, int *rule)
{
    Moves safe = safe_moves(p), m;
    if (*rule = 1, any(m = free_a_shut_in_bishop(p, safe))) return m;
    if (*rule = 2, any(m = rule_2_3_or_4(p, safe, fits_long_diagonal))) return m;
    if (*rule = 3, any(m = rule_2_3_or_4(p, safe, fits_beside_it))) return m;
    if (*rule = 4, any(m = rule_2_3_or_4(p, safe, fits_anywhere))) return m;
    if (*rule = 5, any(m = occupy_the_centre(p, safe))) return m; /* "As in the two rules." */
    *rule = 0;
    return m;
}

/* ---------------------------------------------------------------- the measurement */

#define POSITIONS (1 << 18)
#define NEVER 255
enum { EVERY, SOME };               /* every permitted move must succeed, or one is enough */
enum { MATE_COUNTS, MATE_FAILS };

static Position list[POSITIONS];    /* all legal positions with White to move, our king fixed */
static int listed;

static void list_positions(void)
{
    int dark, light;
    listed = 0;
    EACH(dark, colour[0]) EACH(light, colour[1])
        for (int black = 0; black < 64; black++) {
            Position p = {{dark, light}, black};
            if (legal(p)) list[listed++] = p;
        }
}

/* Backward from the aim. After round n, moves_needed holds the positions from which the aim is reached
 * in at most n White moves against every reply (with EVERY: whichever permitted move White picks; with
 * SOME: White picks well). Positions in which Black can come back again and again are never reached. */
static void solve(const Moves *permitted, int choice, int mate, uint8_t *moves_needed)
{
    static int8_t good[POSITIONS]; /* Black to move: does every reply succeed? -1 = not yet asked */
    memset(moves_needed, NEVER, POSITIONS);
    for (int n = 0; n < listed; n++)
        if (correct_pair_stands(list[n])) moves_needed[position_index(list[n])] = 0;
    for (int round = 1, progress = 1; progress; round++) {
        progress = 0;
        memset(good, -1, POSITIONS);
        for (int n = 0; n < listed; n++) {
            int here = position_index(list[n]), number = 0, successes = 0;
            if (moves_needed[here] < round) continue;
            for (int i = 0, to; i < 2; i++)
                EACH(to, permitted[here].to[i]) {
                    Position after = list[n];
                    after.bishop[i] = to;
                    int8_t *g = &good[position_index(after)];
                    if (*g < 0) {
                        Set replies = black_moves(after);
                        if (!replies) *g = in_check(after) && mate == MATE_COUNTS;
                        else *g = !(replies & (BIT(after.bishop[0]) | BIT(after.bishop[1])));
                        int black;
                        if (*g)
                            EACH(black, replies) {
                                Position next = {{after.bishop[0], after.bishop[1]}, black};
                                *g &= moves_needed[position_index(next)] < round;
                            }
                    }
                    number++, successes += *g;
                }
            if (choice == EVERY ? number && successes == number : successes) {
                moves_needed[here] = round;
                progress = 1;
            }
        }
    }
}

enum { STARTS, NO_DRAWN, NO_FINISH, PAIRED, CAN, CAN_LONGEST, BISHOP_FIELDS };
enum { EVERY_CHOICE, WITHOUT_MATE, SOME_CHOICE, MOST_MOVES, WITHOUT_RULE, MISSED, VERSION_FIELDS };

static void add(long *total, long value, int is_maximum)
{
    if (!is_maximum) *total += value;
    else if (value > *total) *total = value;
}

static void print_bishops(const char *where, const long *b)
{
    printf("%-5s any bishop move: starts %ld  drawn left out %ld  finish left out %ld  already paired %ld"
           "  can %ld  longest %ld\n", where, b[STARTS], b[NO_DRAWN], b[NO_FINISH], b[PAIRED], b[CAN], b[CAN_LONGEST]);
}
static void print_version(const char *where, const char *name, const long *v)
{
    printf("%-5s %-10s: every choice %ld  without early mate %ld  some choice %ld  most moves %ld"
           "  no rule %ld  missed %ld\n", where, name, v[EVERY_CHOICE], v[WITHOUT_MATE], v[SOME_CHOICE],
           v[MOST_MOVES], v[WITHOUT_RULE], v[MISSED]);
}

int main(int argc, char **argv)
{
    static Moves permitted[POSITIONS];
    static uint8_t can[POSITIONS], every[POSITIONS], no_mate[POSITIONS], some[POSITIONS];
    static Moves (*const version[2])(Position, int *) = {two_rules, five_rules};
    static const char *version_name[2] = {"two rules", "five rules"};
    long all_bishops[BISHOP_FIELDS] = {0}, all_versions[2][VERSION_FIELDS] = {{0}};
    int rule;

    make_tables();
    for (int k = 0; k < (argc > 1 ? argc - 1 : 64); k++) {
        our_king = argc > 1 ? SQ(argv[k + 1]) : k;
        char where[3] = {'a' + FILE_OF(our_king), '1' + RANK_OF(our_king), 0};
        list_positions();

        long b[BISHOP_FIELDS] = {0};
        for (int n = 0; n < listed; n++) permitted[position_index(list[n])] = legal_moves(list[n]);
        solve(permitted, SOME, MATE_COUNTS, can);
        for (int n = 0; n < listed; n++) {
            int kind = kind_of_start(list[n]), needed = can[position_index(list[n])];
            b[NO_DRAWN] += kind == DRAWN;
            b[NO_FINISH] += kind == SPECIAL_FINISH;
            if (kind != COUNTS) continue;
            b[STARTS]++;
            b[PAIRED] += needed == 0;
            b[CAN] += needed != NEVER;
            if (needed != NEVER) add(&b[CAN_LONGEST], needed, 1);
        }
        print_bishops(where, b);
        for (int i = 0; i < BISHOP_FIELDS; i++) add(&all_bishops[i], b[i], i == CAN_LONGEST);

        for (int w = 0; w < 2; w++) {
            long v[VERSION_FIELDS] = {0};
            for (int n = 0; n < listed; n++) permitted[position_index(list[n])] = version[w](list[n], &rule);
            solve(permitted, EVERY, MATE_COUNTS, every);
            solve(permitted, EVERY, MATE_FAILS, no_mate);
            solve(permitted, SOME, MATE_COUNTS, some);
            for (int n = 0; n < listed; n++) {
                int here = position_index(list[n]);
                if (kind_of_start(list[n]) != COUNTS) continue;
                v[EVERY_CHOICE] += every[here] != NEVER;
                v[WITHOUT_MATE] += no_mate[here] != NEVER;
                v[SOME_CHOICE] += some[here] != NEVER;
                if (every[here] != NEVER) add(&v[MOST_MOVES], every[here], 1);
                v[WITHOUT_RULE] += !any(permitted[here]) && every[here] != 0;
                v[MISSED] += can[here] != NEVER && every[here] == NEVER;
            }
            print_version(where, version_name[w], v);
            for (int i = 0; i < VERSION_FIELDS; i++) add(&all_versions[w][i], v[i], i == MOST_MOVES);
        }
        fflush(stdout);
    }
    print_bishops("total", all_bishops);
    for (int w = 0; w < 2; w++) print_version("total", version_name[w], all_versions[w]);
    return 0;
}
