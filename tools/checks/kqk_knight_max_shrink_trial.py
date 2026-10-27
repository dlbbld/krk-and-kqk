"""Reconstruct and measure the literal Knight Approach phase-two replacement.

The pinned source stays unchanged in the working checkout. This committed
generator replaces only phase two in a separate build, preserving phase three
and all its continuations. No corner or one-line finishing fallback is added.
Run in Ubuntu/WSL with --output and --patch naming retained evidence files.
"""
import argparse
from collections import Counter
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = '9025d3aa6f2ebf121839a389f8505607e60aca2b'
SOURCE = 'src/kqk/knight_approach.rs'
SELF = 'tools/checks/kqk_knight_max_shrink_trial.py'

PLAY = '''impl Play {
    pub fn new(king: u8, queen: u8, black: u8) -> Self {
        Self { phase: starting_phase(king, queen, black) }
    }

    pub fn moves(&self, king: u8, queen: u8, black: u8) -> Vec<Action> {
        if !legal_wtm(king, queen, black) { return Vec::new(); }
        let mut legal = Vec::new();
        white_moves(king, queen, black, &mut legal);
        let phase = match self.phase {
            Phase::BuildCage => starting_phase(king, queen, black),
            Phase::ShrinkCage if shrink_cage(king, queen, black, &legal).is_empty() => {
                Phase::ReachFinalCage
            }
            phase => phase,
        };
        // A1 is attempted before entering phase three, even if a final cage
        // already exists. There is no unrequested final-cage exclusion in A1.
        if matches!(phase, Phase::ReachFinalCage | Phase::Mate) {
            if let Some(squares) = final_squares(king, queen, black) {
                if king == squares.support_mating_square {
                    let moves = legal.iter().copied()
                        .filter(|&(k,q)| k == king && q == squares.mating_square).collect();
                    return actions(Rule::M2, moves, Phase::Mate);
                }
                return actions(Rule::M1,
                    reach_support(king, queen, black, squares.support_mating_square, &legal), Phase::Mate);
            }
        }
        let (rule,moves) = match phase {
            Phase::BuildCage => build_cage(king, queen, black, &legal),
            Phase::ShrinkCage => (Rule::A1, shrink_cage(king, queen, black, &legal)),
            Phase::ReachFinalCage => reach_final_cage(king, queen, black, &legal),
            Phase::Mate => return Vec::new(),
        };
        let next_phase = match rule {
            Rule::C1 => Phase::ShrinkCage,
            Rule::A1 => Phase::ReachFinalCage,
            _ => phase,
        };
        let mut choices = actions(rule, moves, next_phase);
        for action in &mut choices {
            if matches!(rule, Rule::F1 | Rule::F4)
                && final_squares(action.movement.0, action.movement.1, black).is_some() {
                action.next_phase = Phase::Mate;
            }
        }
        choices
    }

    pub fn advance(&mut self, action: Action) { self.phase = action.next_phase; }
}

fn starting_phase(king: u8, queen: u8, black: u8) -> Phase {
    if cage(king, queen, black).is_none() { return Phase::BuildCage; }
    let mut legal = Vec::new();
    white_moves(king, queen, black, &mut legal);
    if !shrink_cage(king, queen, black, &legal).is_empty() { Phase::ShrinkCage }
    else if final_squares(king, queen, black).is_some() { Phase::Mate }
    else { Phase::ReachFinalCage }
}

'''

SHRINK = '''fn shrink_cage(king: u8, queen: u8, black: u8, legal: &[Move]) -> Vec<Move> {
    let Some(here) = cage(king, queen, black) else { return Vec::new(); };
    let candidates = cage_moves(king, queen, black, false, legal).into_iter()
        .filter(|c| guarded_or_not_attacked(king, c.square, black)
            && cage(king, c.square, black).unwrap().size() < here.size())
        .collect::<Vec<_>>();
    let minimum = candidates.iter().map(|c| cage(king,c.square,black).unwrap().size()).min();
    candidates.iter()
        .filter(|c| Some(cage(king,c.square,black).unwrap().size()) == minimum)
        .map(|c| (king,c.square)).collect()
}

'''


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def lf(data):
    return data.replace(b'\r\n', b'\n')


def base_files():
    names = git('ls-tree', '-r', '--name-only', BASE, '--', 'src', 'Cargo.toml', 'Cargo.lock').decode().splitlines()
    return {name: lf(git('show', BASE + ':' + name)) for name in names}


def generate(data):
    text = data.decode()
    text = text.replace('    K1,\n    K2,\n    K3,\n', '    A1,\n')
    text = text.replace('pub const RULES: [Rule; 13]', 'pub const RULES: [Rule; 11]')
    text = text.replace('    Rule::K1,\n    Rule::K2,\n    Rule::K3,\n', '    Rule::A1,\n')
    old_labels = '''            Self::K1 => "K1 Bring the queen to knight distance",
            Self::K2 => "K2 Reposition the queen",
            Self::K3 => "K3 Create the final cage",
'''
    assert old_labels in text
    text = text.replace(old_labels, '            Self::A1 => "A1 Shrink as much as possible",\n')
    start = text.index('pub enum Phase {')
    end = text.index('\n}\n', start) + 3
    text = text[:start] + '''pub enum Phase {
    BuildCage,
    ShrinkCage,
    ReachFinalCage,
    Mate,
}
''' + text[end:]
    start = text.index('impl Play {')
    end = text.index('fn actions(', start)
    text = text[:start] + PLAY + text[end:]
    start = text.index('fn reach_knight_distance(')
    end = text.index('fn reach_final_cage(', start)
    text = text[:start] + SHRINK + text[end:]
    start = text.index('fn adjacent_wall(')
    end = text.index('fn chebyshev(', start)
    text = text[:start] + text[end:]
    text = text.replace('Move-specific safety belongs in C1 and K2.',
                        'Move-specific safety belongs in C1 and A1.')
    assert 'K1' not in text and 'K2' not in text and 'K3' not in text
    return text.encode()


def digest(files):
    names = re.findall(r'"([^"]+)"', files['src/lib.rs'].decode().split('pub const SOURCE_FILES:',1)[1].split('= [',1)[1].split('];',1)[0])
    value = 0xcbf29ce484222325
    for name in names:
        for byte in files[name]:
            value = ((value ^ byte) * 0x100000001b3) & 0xffffffffffffffff
    return f'{value:016x}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--patch', type=Path, required=True)
    args = parser.parse_args()
    checker_commit = git('log','-1','--format=%H','--',SELF).decode().strip()
    checker_bytes = lf(Path(__file__).read_bytes())
    assert checker_bytes == lf(git('show',checker_commit + ':' + SELF))
    original = base_files()
    files = dict(original)
    files[SOURCE] = generate(original[SOURCE])
    identity = digest(files)
    project = ROOT / 'target/kqk-knight-max-shrink-trial'
    for name,data in files.items():
        path = project / name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    patch = ''.join(difflib.unified_diff(original[SOURCE].decode().splitlines(True),
                                        files[SOURCE].decode().splitlines(True),
                                        fromfile='a/'+SOURCE,tofile='b/'+SOURCE)).encode()
    build = ROOT / 'target/wsl-tests/knight-max-shrink-trial'
    subprocess.run(['cargo','build','--release','--manifest-path',str(project/'Cargo.toml'),
                    '--target-dir',str(build),'--bin','kqk_daniel'],check=True)
    binary = build / 'release/kqk_daniel'
    reported = subprocess.check_output([str(binary),'build-id'],text=True).strip()
    assert reported == identity
    audit = subprocess.check_output([str(binary),'--knight-approach','audit'],text=True)
    graph = project / 'graph.tsv'
    with graph.open('wb') as stream:
        subprocess.run([str(binary),'--knight-approach','graph'],stdout=stream,check=True)
    nodes, edges = [], []
    with graph.open() as stream:
        assert stream.readline().strip() == 'source\t'+identity
        for line in stream:
            p = line.rstrip('\n').split('\t')
            if p[0] == 'node':
                assert int(p[1]) == len(nodes)
                nodes.append(dict(id=int(p[1]),root=p[2]=='1',failed=p[3]=='1',
                                  value=None if p[4]=='-' else int(p[4]),fen=p[5],memory=p[6]))
                edges.append([])
            elif p[0] == 'edge':
                edges[int(p[1])].append(dict(white=p[3],black=p[4],target=None if p[5]=='-' else int(p[5]),rule=p[6]))
    roots = [n for n in nodes if n['root']]
    bad = [n for n in roots if n['value'] is None]
    failure_examples = []
    for root in bad[:8]:
        current, seen, path = root['id'],set(),[]
        while current not in seen and not nodes[current]['failed']:
            seen.add(current)
            edge = next(e for e in edges[current] if e['target'] is not None and nodes[e['target']]['value'] is None)
            path.append(dict(fen=nodes[current]['fen'],memory=nodes[current]['memory'],**edge))
            current = edge['target']
        failure_examples.append(dict(root=root,path=path,stop=nodes[current],cycle=current in seen,
                                     stop_edges=edges[current][:12]))
    # Reconstruct from the pinned base and generator again at recording time.
    reconstructed = base_files()
    reconstructed[SOURCE] = generate(reconstructed[SOURCE])
    assert digest(reconstructed) == identity
    assert all((project/name).read_bytes() == data for name,data in reconstructed.items())
    assert checker_bytes == lf(Path(__file__).read_bytes())
    result = dict(base_commit=BASE,checker_commit=checker_commit,
                  checker_sha256_lf=hashlib.sha256(checker_bytes).hexdigest(),
                  source_identity=identity,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                  patch_sha256_lf=hashlib.sha256(patch).hexdigest(),graph_sha256=hashlib.sha256(graph.read_bytes()).hexdigest(),
                  reconstruction_verified_at_recording=True,
                  platform='Ubuntu through WSL; separate target/wsl-tests build; native Windows execution not claimed',
                  scope='Literal replacement of phase two by one A1 attempt; unchanged phase three; no added finishing route',
                  audit=audit,legal_starts=len(roots),mating_starts=len(roots)-len(bad),failing_starts=len(bad),
                  reachable_states=len(nodes),edges=sum(map(len,edges)),intrinsically_failed_states=sum(n['failed'] for n in nodes),
                  maximum_over_mating_starts=max(n['value'] for n in roots if n['value'] is not None),
                  failed_memory_counts=dict(Counter(n['memory'] for n in nodes if n['failed'])),
                  failure_examples=failure_examples,
                  all_starts_mate=not bad)
    for path,data in [(args.patch,patch),(args.output,(json.dumps(result,indent=2)+'\n').encode())]:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)
    print(json.dumps({k:v for k,v in result.items() if k != 'failure_examples'},indent=2))
    for row in failure_examples[:2]: print(json.dumps(row,indent=2))


if __name__ == '__main__':
    main()
