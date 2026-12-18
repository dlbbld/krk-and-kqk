# Exact certificate check (written independently from the theorem, not from the branch's code).
# Theorem: Q substochastic on transient White states, absorption = mate. If V >= 0 and
# d = V - Q V satisfies 0 < Lo <= d(s) <= Hi on every state, then (I-Q)^{-1} >= 0 gives
#   V = (I-Q)^{-1} d  in  [Lo*E, Hi*E]  componentwise,  hence  V(s0)/Hi <= E(s0) <= V(s0)/Lo.
# (V(mate)=0 is implicit: mating moves contribute nothing to Q V.)
import sys
from fractions import Fraction
chain, vfile = sys.argv[1], sys.argv[2]
V = [int(l, 16) for l in open(vfile)]
import struct
data = open(chain, 'rb').read()
pos = 0; s = 0
lo = hi = None
while pos < len(data):
    nW, mates, k = struct.unpack_from('<3i', data, pos); pos += 12
    acc = 0
    for e in range(k):
        j, c = struct.unpack_from('<2i', data, pos); pos += 8
        acc += c * V[j]
    assert V[s] >= 0
    D = 840 * nW
    num = D * V[s] - acc          # d(s) = num / D, exactly
    # compare num/D with current extremes
    if lo is None:
        lo = hi = (num, D)
    else:
        if num * lo[1] < lo[0] * D: lo = (num, D)
        if num * hi[1] > hi[0] * D: hi = (num, D)
    s += 1
assert s == len(V), (s, len(V))
Lo, Hi = Fraction(*lo), Fraction(*hi)
assert Lo > 0, "decrease not positive"
lower, upper = V[0] / Hi, V[0] / Lo
def trunc(x, dps):
    q = (x.numerator * 10**dps) // x.denominator
    ip, fp = divmod(q, 10**dps)
    return f"{ip:,}.{fp:0{dps}d}"
print(f"states {s}; d range relative width {float((Hi-Lo)/Lo):.3e}")
print(f"lower {trunc(lower, 30)}")
print(f"upper {trunc(upper, 30)}")
# longest common decimal prefix
for dps in range(40, -1, -1):
    if trunc(lower, dps) == trunc(upper, dps):
        print(f"certified to {dps} decimals: {trunc(lower, dps)}")
        break
