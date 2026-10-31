//! Isolated diagnostic: optimize ONLY 2.R5/2.F5, preserving every other choice.
//! Link the committed production library; no production patch is applied.
//! Input: one `king rook black` (a1=0) per line. Output: replayable TSV graph.
extern crate krk_and_kqk;

use krk_and_kqk::{core, krk::half::{self, Action, Play, Rule}};
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap};
use std::io::{self, BufRead, Write};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
struct State { k: u8, r: u8, b: u8, play: Play }
struct Choice { action: Action, replies: Vec<(Option<u8>, Option<usize>)>, bad: bool }
struct Node { state: State, approach: bool, choices: Vec<Choice> }

fn intern(s: State, ids: &mut HashMap<State, usize>, nodes: &mut Vec<Node>) -> usize {
    if let Some(&i) = ids.get(&s) { return i; }
    let i = nodes.len();
    ids.insert(s, i);
    nodes.push(Node { state: s, approach: false, choices: vec![] });
    i
}

fn main() {
    let optimize = match std::env::args().nth(1).as_deref() {
        Some("baseline") => false, Some("king") => true,
        _ => panic!("expected baseline or king"),
    };
    let mut nodes = Vec::new();
    let mut ids = HashMap::new();
    let mut roots = Vec::new();
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let p: Vec<u8> = line.split_whitespace().map(|s| s.parse().unwrap()).collect();
        assert_eq!(p.len(), 3);
        let (k,r,b) = (p[0],p[1],p[2]);
        assert!(core::legal_wtm(k,r,b));
        roots.push(intern(State { k,r,b,play: Play::new(k,r,b) }, &mut ids, &mut nodes));
    }
    let mut i = 0;
    while i < nodes.len() {
        let State { k,r,b,play } = nodes[i].state;
        let original = play.moves(k,r,b);
        let approach = !original.is_empty() && original.iter().all(|a| matches!(a.rule, Rule::FR5 | Rule::FF5));
        nodes[i].approach = approach;
        let actions = if optimize && approach {
            assert_eq!(original.len(), 1);
            let base = original[0];
            let axis = base.next_axis.unwrap();
            let mut legal = Vec::new(); core::white_moves(k,r,b,&mut legal);
            let expanded: Vec<_> = legal.into_iter().filter(|&(nk,nr)| {
                nk != k && nr == r && half::cage(nk,r,b,axis).is_some() && core::rook_safe(r,b,nk)
            }).map(|movement| Action { movement, ..base }).collect();
            assert!(expanded.contains(&base));
            expanded
        } else { original };
        let mut choices = Vec::new();
        for action in actions {
            let (nk,nr) = action.movement;
            let mut next_play = play; next_play.advance(action);
            let mut blacks = Vec::new(); core::black_moves(nk,nr,b,&mut blacks);
            let mut bad = false;
            let mut replies = Vec::new();
            if blacks.is_empty() {
                bad = !core::rook_hits(nr,b,nk);
                replies.push((None,None));
            }
            for (nb,capture) in blacks {
                if capture { bad = true; replies.push((Some(nb),None)); }
                else {
                    let child = intern(State { k:nk,r:nr,b:nb,play:next_play }, &mut ids,&mut nodes);
                    replies.push((Some(nb),Some(child)));
                }
            }
            choices.push(Choice { action,replies,bad });
        }
        nodes[i].choices = choices;
        i += 1;
    }
    // AND over all Black replies; MIN over approach choices only. All other
    // permitted White choices are adversarial, as in the original guarantee.
    let mut parents = vec![Vec::<(usize,usize)>::new(); nodes.len()];
    let mut remaining: Vec<Vec<usize>> = nodes.iter().map(|n| vec![0;n.choices.len()]).collect();
    let mut action_max = remaining.clone();
    let mut state_remaining: Vec<_> = nodes.iter().map(|n| n.choices.len()).collect();
    let mut state_max = vec![0;nodes.len()];
    let mut values = vec![None;nodes.len()];
    let mut heap = BinaryHeap::new();
    for (p,node) in nodes.iter().enumerate() {
        for (a,c) in node.choices.iter().enumerate() {
            if c.bad { remaining[p][a] = usize::MAX; continue; }
            for &(_,child) in &c.replies {
                if let Some(child) = child { remaining[p][a] += 1; parents[child].push((p,a)); }
            }
            if remaining[p][a] == 0 { heap.push(Reverse((1usize,p,a))); }
        }
    }
    while let Some(Reverse((v,p,_a))) = heap.pop() {
        if values[p].is_some() { continue; }
        state_remaining[p] -= 1;
        state_max[p] = state_max[p].max(v);
        if !(optimize && nodes[p].approach) && state_remaining[p] != 0 { continue; }
        values[p] = Some(state_max[p]);
        for &(parent,a) in &parents[p] {
            remaining[parent][a] -= 1;
            action_max[parent][a] = action_max[parent][a].max(state_max[p]);
            if remaining[parent][a] == 0 {
                heap.push(Reverse((action_max[parent][a]+1,parent,a)));
            }
        }
    }
    let mut out = io::BufWriter::new(io::stdout().lock());
    writeln!(out,"source\t{}",krk_and_kqk::build_id()).unwrap();
    writeln!(out,"mode\t{}",if optimize {"king"} else {"baseline"}).unwrap();
    for root in roots { writeln!(out,"root\t{root}").unwrap(); }
    for (i,n) in nodes.iter().enumerate() {
        let State {k,r,b,play} = n.state;
        writeln!(out,"node\t{i}\t{k}\t{r}\t{b}\t{}\t{}\t{play:?}",u8::from(n.approach),values[i].map_or("-".to_string(),|v|v.to_string())).unwrap();
        for (a,c) in n.choices.iter().enumerate() {
            let (nk,nr) = c.action.movement;
            writeln!(out,"action\t{i}\t{a}\t{nk}\t{nr}\t{}\t{}",u8::from(c.bad),c.action.rule.label()).unwrap();
            for &(nb,child) in &c.replies {
                writeln!(out,"reply\t{i}\t{a}\t{}\t{}",nb.map_or("-".to_string(),|x|x.to_string()),child.map_or("-".to_string(),|x|x.to_string())).unwrap();
            }
        }
    }
}
