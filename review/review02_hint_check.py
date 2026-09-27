"""Exhaustively check the stateful hints as restrictions of the base policy.

Run from any directory: python review/review02_hint_check.py
Requires rustc and the release krk_daniel binary. Production source is never edited.
The temporary diagnostic uses the current Rust functions, but derives the expected
hint restriction separately using direct board-coordinate cage depths.
"""
import os
from pathlib import Path
import re
import subprocess
import tempfile


DIAGNOSTIC = r'''
fn review_depth(wk: u8, wr: u8, bk: u8, axis: usize) -> Option<i32> {
    let coordinate = |sq: u8| -> i32 {
        if axis == 0 { (sq / 8) as i32 } else { (sq % 8) as i32 }
    };
    let (k, r, b) = (coordinate(wk), coordinate(wr), coordinate(bk));
    if (k-r)*(b-r) >= 0 { None }
    else { Some(if b > r { 7-r } else { r }) }
}

fn main() {
    set_rule0(THE_METHOD.mates != "required");
    let mut consulted = 0usize;
    let mut changed = [0usize; 2];
    let mut cen = FollowCensus::default();
    for i in 0..64*64*64 {
        let (wk, wr, bk) = unidx(i);
        if !legal_wtm(wk, wr, bk) || q1_owns(wk, wr, bk) { continue; }
        let depths = [review_depth(wk,wr,bk,0), review_depth(wk,wr,bk,1)];
        for hold in 0..3u8 {
            if hold > 0 && depths[(hold-1) as usize].is_none() { continue; }
            consulted += 1;
            let base = stateful_acts(wk,wr,bk,hold,THE_METHOD,&mut cen);
            for (j, mode) in ["narrow", "fast"].iter().enumerate() {
                let mut expected = Vec::new();
                for axis in 0..2usize {
                    let Some(depth) = depths[axis] else { continue; };
                    if hold != 0 && hold as usize != axis+1 { continue; }
                    let mut branch = stateful_acts(wk,wr,bk,(axis+1) as u8,THE_METHOD,&mut cen);
                    let switch: Vec<_> = branch.iter().copied().filter(|&((nk,nr),nh)| {
                        nh as usize == 2-axis && (*mode == "fast" ||
                            (depth > 2 && review_depth(nk,nr,bk,1-axis) == Some(2)))
                    }).collect();
                    if !switch.is_empty() { branch = switch; }
                    for mv in branch {
                        if !expected.contains(&mv) { expected.push(mv); }
                    }
                }
                if depths == [None,None] { expected = base.clone(); }
                let mut actual = stateful_acts(wk,wr,bk,hold,Method {axis: mode,..THE_METHOD},&mut cen);
                assert!(!actual.is_empty(), "empty hint set at {} hold {}",fen(wk,wr,bk,true),hold);
                assert!(actual.iter().all(|mv| base.contains(mv)), "hint broadened policy at {} hold {}",fen(wk,wr,bk,true),hold);
                actual.sort_unstable(); expected.sort_unstable();
                assert_eq!(actual,expected,"hint mismatch at {} hold {} mode {}",fen(wk,wr,bk,true),hold,mode);
                let mut sorted_base = base.clone(); sorted_base.sort_unstable();
                if actual != sorted_base { changed[j] += 1; }
            }
        }
    }
    assert_eq!(consulted,275472);
    assert!(changed.iter().all(|&n| n > 0), "a hint did not change any choices");
    println!("Hint restriction checks: {consulted} states per hint; zero mismatches, zero added moves, zero empty action sets");
    println!("States whose choices are restricted: narrow={}, fast={}",changed[0],changed[1]);
}
'''


def main():
    repo = Path(__file__).resolve().parents[1]
    source = (repo / 'src/bin/krk_multi.rs').read_text(encoding='utf-8')
    dependency = repo / 'src/bin/krk_daniel.rs'
    source, n = re.subn(r'#\[path = "[^"]+"\]',
                        lambda _: '#[path = "' + dependency.as_posix() + '"]',
                        source, count=1)
    assert n == 1, 'Expected the krk_daniel module import'
    source, n = re.subn(r'^fn main\(\) \{', 'fn original_main() {', source,
                        count=1, flags=re.MULTILINE)
    assert n == 1, 'Expected one diagnostic entry point'
    executable = repo / 'target/release' / ('review02_hint_check.exe' if os.name == 'nt' else 'review02_hint_check')
    assert executable.parent.is_dir(), 'Build release krk_daniel first'
    # Runtime policy overrides would change the baseline under review. Clear
    # names read by either source, without modifying the caller's environment.
    env = os.environ.copy()
    texts = source + dependency.read_text(encoding='utf-8')
    for name in re.findall(r'(?:std::)?env::var\("([A-Z0-9_]+)"\)', texts):
        env.pop(name, None)
    with tempfile.TemporaryDirectory(prefix='review02-', dir=repo / 'target') as tmp:
        diagnostic = Path(tmp) / 'review02_hint_check.rs'
        diagnostic.write_text(source + '\n' + DIAGNOSTIC, encoding='utf-8')
        subprocess.run(['rustc', '--edition=2024', '-O', str(diagnostic), '-o', str(executable)],
                       cwd=repo, check=True)
        subprocess.run([str(executable)], cwd=repo, env=env, check=True)


if __name__ == '__main__':
    main()
