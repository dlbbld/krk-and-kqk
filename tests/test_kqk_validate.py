#!/usr/bin/env python3
"""Does tools/kqk_validate.py actually reject a lying producer?

    .venv/bin/python tests/test_kqk_validate.py

The KQK validator exists because the queen method's figures rested on the
binary's own report.  A validator is only worth the lies it catches, and the KRK
side learned that the hard way: `krk_validate.py` once reported "400/400
verified" for a configuration with 3,252 known failures.

None of the four KQK control variables changes the ruled method's allowed-set map,
so there is no env flag that produces a genuinely different configuration to test
against.  Each case below therefore builds a STUB that forwards every mode to the
real binary and corrupts exactly one thing, and asserts the validator rejects it
with the expected code.  One mutation per case: a stub that changed two things
would pass for the wrong reason.
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
REAL = os.path.join(ROOT, "target", "release", "kqk_daniel")
WORK = tempfile.mkdtemp(prefix="kqk-val-")
RESULTS = []

STUB = '''#!/usr/bin/env python3
import subprocess, sys
REAL = %r
r = subprocess.run([REAL] + sys.argv[1:], capture_output=True, text=True)
out = r.stdout
%s
sys.stdout.write(out)
sys.stderr.write(r.stderr)
sys.exit(r.returncode)
'''


def case(name, body, want_code):
    path = os.path.join(WORK, re.sub(r"\W+", "_", name) + ".py")
    open(path, "w").write(STUB % (REAL, body))
    r = subprocess.run([PY, os.path.join(ROOT, "tools", "kqk_validate.py"),
                        "--n", "12", "--bin", path],
                       capture_output=True, text=True, cwd=ROOT)
    rejected = r.returncode != 0
    right = want_code in r.stdout
    ok = rejected and right
    RESULTS.append((ok, name))
    detail = ("rejected" if rejected else "ACCEPTED") + \
             (f", code {want_code}" if right else f", WRONG code: wanted {want_code}")
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        tail = [l for l in r.stdout.strip().split("\n") if l.strip()][-3:]
        for l in tail:
            print(f"        {l}")


def main():
    if not os.path.exists(REAL):
        sys.exit("build first: cargo build --release --bin kqk_daniel")
    print("does the KQK validator reject a lying producer?")

    # 1. the population: one position dropped from the allowed-set map
    case("a position missing from the allowed-set map",
         "if sys.argv[1] == 'allmoves':\n"
         "    out = '\\n'.join(out.strip().split('\\n')[1:]) + '\\n'",
         "b7e221")

    # 2. the configuration identity: one position's allowed SET widened
    case("an allowed set altered, population intact",
         "if sys.argv[1] == 'allmoves':\n"
         "    ls = out.strip().split('\\n')\n"
         "    ls[0] = ls[0] + ' Qa1'\n"
         "    out = '\\n'.join(ls) + '\\n'",
         "f31e07")

    # 3. a position the method cannot win, reported as winnable
    case("a position valued as unresolved",
         "if sys.argv[1] == 'values':\n"
         "    ls = out.strip().split('\\n')\n"
         "    ls[0] = ls[0].split()[0] + ' -1'\n"
         "    out = '\\n'.join(ls) + '\\n'",
         "1f8a62")

    # 4. the binary's summary disagreeing with its own per-position values
    case("the summary contradicts the values",
         "if sys.argv[1] == 'audit_l_establish':\n"
         "    out = out.replace('144508/144508', '144507/144508')",
         "2e55fc")

    # 5. a replayed line cut short: it still mates nowhere, so the replay must fail
    case("a generated line truncated",
         "if sys.argv[1] == 'worst_l_establish':\n"
         "    ls = []\n"
         "    for l in out.strip().split('\\n'):\n"
         "        if ' | ' in l:\n"
         "            f, m = l.split(' | ', 1)\n"
         "            l = f + ' | ' + ' '.join(m.split()[:-2])\n"
         "        ls.append(l)\n"
         "    out = '\\n'.join(ls) + '\\n'",
         "aa7721")

    # 6. a rule count moved: the census is pinned, so this must be caught
    case("a rule count altered",
         "if sys.argv[1] == 'rules':\n"
         "    out = out.replace('72020', '72019')",
         "9b07e1")

    # 7. a named rule stops firing altogether
    case("a named rule no longer fires",
         "if sys.argv[1] == 'rules':\n"
         "    out = '\\n'.join(l for l in out.split('\\n')"
         "                   if 'K2 knight-post step' not in l)",
         "c6e240")

    # 8. an evidence-producing child fails: rejection must be reported rather
    # than the validator crashing while it tries to divide by an empty dump.
    case("the value producer exits nonzero",
         "if sys.argv[1] == 'values':\n"
         "    sys.stderr.write('controlled producer failure\\n')\n"
         "    sys.exit(7)",
         "4a1c90")

    bad = [n for ok, n in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} rejection paths bound")
    if bad:
        print("  NOT BOUND: " + "; ".join(bad))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
