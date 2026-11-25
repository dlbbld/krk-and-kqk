//! Command-line access to the fixed methods and their all-choice measurement.

use crate::measurement::{self, Measurement, Method};
use krk_and_kqk::kqk::{knight_follow, knight_push};
use krk_and_kqk::krk::half;
use krk_and_kqk::krk::quarter;
use std::io::{self, Read};

pub fn run(mut method: Method) -> Result<(), String> {
    let queen_program = method.is_queen();
    let mut args = Vec::new();
    let mut selected = false;
    for argument in std::env::args().skip(1) {
        let selection = match argument.as_str() {
            "--half" if queen_program => Some(Method::QueenHalf),
            "--half-check" if queen_program => Some(Method::QueenHalfCheck),
            "--half-opposition" if queen_program => Some(Method::QueenHalfOpposition),
            "--quarter" if queen_program => Some(Method::QueenQuarter),
            "--knight-follow" if queen_program => Some(Method::Queen),
            "--knight-push" if queen_program => Some(Method::QueenPush),
            "--daniel" | "--half" => Some(Method::Half),
            "--half-optimized" => Some(Method::HalfOptimized),
            "--quarter" => Some(Method::Quarter),
            "--quarter-final-rank" => Some(Method::QuarterFinalRank),
            "--quarter-rank-chase" => Some(Method::QuarterRankChase),
            "--quarter-half-finish" => Some(Method::QuarterHalfFinish),
            "--quarter-fixed-play" => Some(Method::QuarterFixedPlay),
            "--quarter-opposition-mate" => Some(Method::QuarterOppositionMate),
            "--quarter-edge-opposition" => Some(Method::QuarterEdgeOpposition),
            _ => None,
        };
        if let Some(selection) = selection {
            if (queen_program && !selection.is_queen()) || selected {
                return Err("select one method".into());
            }
            method = selection;
            selected = true;
        } else {
            args.push(argument);
        }
    }
    let mode = args.first().map(String::as_str).unwrap_or("help");
    let command = mode;
    match command {
        "help" | "--help" | "-h" => help(),
        "build-id" => println!("{}", krk_and_kqk::build_id()),
        "labels" => labels(method),
        "graph" => Measurement::new(method)
            .print_graph()
            .map_err(|error| error.to_string())?,
        "audit" => Measurement::new(method).report(),
        "game" => {
            let measurement = Measurement::new(method);
            for fen in input_fens(&args[1..])? {
                let line = measurement
                    .longest_line(&fen)
                    .map_err(|error| format!("{fen}: {error}"))?;
                println!("{fen} | {}", line.join(" "));
            }
        }
        "moves" => {
            for fen in input_fens(&args[1..])? {
                measurement::print_moves(method, &fen)?;
            }
        }
        "finish-squares" if matches!(method, Method::Queen | Method::QueenPush) => {
            for fen in input_fens(&args[1..])? {
                let (king, queen, black) = method.parse(&fen).ok_or("invalid FEN")?;
                let squares = if method == Method::QueenPush {
                    knight_push::final_squares(king, queen, black)
                        .map(|s| vec![s.cage_lock_square, s.support_mating_square, s.mating_square])
                } else {
                    knight_follow::final_squares(king, queen, black)
                        .map(|s| vec![s.cage_lock_square, s.support_mating_square, s.mating_square])
                }
                .unwrap_or_default();
                println!(
                    "{fen} | {}",
                    squares
                        .into_iter()
                        .map(krk_and_kqk::board::square_name)
                        .collect::<Vec<_>>()
                        .join(" ")
                );
            }
        }
        "half-moves" if matches!(method, Method::Half | Method::HalfOptimized) => {
            // rank-step2 etc. resume inside 2.R5/2.F5 Check with mate trap.
            let (axis, step) = match args.get(1).map(String::as_str) {
                Some("none") => (None, None),
                Some("rank") => (Some(half::Axis::Rank), None),
                Some("file") => (Some(half::Axis::File), None),
                Some("rank-step2") => (Some(half::Axis::Rank), Some(2)),
                Some("file-step2") => (Some(half::Axis::File), Some(2)),
                Some("rank-step3") => (Some(half::Axis::Rank), Some(3)),
                Some("file-step3") => (Some(half::Axis::File), Some(3)),
                _ => {
                    return Err(
                        "half-moves requires none, rank, file, rank-step2, file-step2, rank-step3 or file-step3"
                            .into(),
                    );
                }
            };
            for fen in input_fens(&args[2..])? {
                let (king, rook, black) = Method::Half.parse(&fen).ok_or("invalid KRK FEN")?;
                let optimized = method == Method::HalfOptimized;
                let moves = match (axis, step) {
                    (Some(axis), Some(step)) => {
                        half::mate_trap_moves(king, rook, black, axis, step, optimized)
                    }
                    _ if optimized => half::optimized_moves(king, rook, black, axis),
                    _ => half::allowed_moves(king, rook, black, axis),
                };
                let moves = moves
                    .into_iter()
                    .map(|action| {
                        let (next_king, next_rook) = action.movement;
                        let (from, to) = if next_king != king {
                            (king, next_king)
                        } else {
                            (rook, next_rook)
                        };
                        let axis = match action.next_axis {
                            None => 0,
                            Some(half::Axis::Rank) => 1,
                            Some(half::Axis::File) => 2,
                        };
                        // A third field names the mate trap step that follows.
                        let step = match action.rule {
                            half::Rule::PushR | half::Rule::PushF => ":2",
                            half::Rule::WaitR | half::Rule::WaitF => ":3",
                            _ => "",
                        };
                        format!(
                            "{}{}:{axis}{step}",
                            krk_and_kqk::board::square_name(from),
                            krk_and_kqk::board::square_name(to)
                        )
                    })
                    .collect::<Vec<_>>();
                println!("{fen} | {}", moves.join(" "));
            }
        }
        _ => {
            return Err(format!(
                "unknown command {mode:?}; use help for the current method commands"
            ));
        }
    }
    Ok(())
}

fn input_fens(arguments: &[String]) -> Result<Vec<String>, String> {
    if !arguments.is_empty() {
        return Ok(arguments.to_vec());
    }
    let mut input = String::new();
    io::stdin()
        .read_to_string(&mut input)
        .map_err(|error| error.to_string())?;
    Ok(input
        .lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .map(str::to_owned)
        .collect())
}

fn labels(method: Method) {
    match method {
        Method::Half | Method::HalfOptimized | Method::HalfOneStrip => {
            use half::Rule::*;
            for rule in [
                TrapStepF, TrapWaitF, TrapMateF, TrapStep, TrapWait, TrapMate, B1, B2, B3, B4, FR0,
                FR1, FR2, FR3, FR4, PushR, WaitR, MateR, FR5, FR6, FF0, FF1, FF2, FF3, FF4, PushF,
                WaitF, MateF, FF5, FF6,
            ] {
                if (method != Method::Half || !matches!(rule, FR0 | FF0))
                    && (method == Method::Half
                        || !matches!(rule, PushR | WaitR | MateR | PushF | WaitF | MateF))
                {
                    println!("{}", rule.label());
                }
            }
        }
        Method::Quarter => {
            // 1.1 and 2.1 have no label of their own: every move they select
            // is a named step of the corner mating task.
            for rule in quarter::RULES {
                match rule {
                    quarter::Rule::C1 => {
                        quarter::TASK_LABELS_C1.iter().for_each(|l| println!("{l}"))
                    }
                    quarter::Rule::B1 => {
                        quarter::TASK_LABELS_B1.iter().for_each(|l| println!("{l}"))
                    }
                    _ => println!("{}", rule.label()),
                }
            }
        }
        Method::QuarterFinalRank => {
            for rule in quarter::RULES {
                println!("{}", rule.label());
            }
            println!("Quick mating task");
            for label in krk_and_kqk::krk::quarter_final_rank::LABELS {
                println!("{label}");
            }
        }
        Method::QuarterRankChase => {
            for rule in quarter::RULES {
                println!("{}", rule.label());
            }
            println!("Quick mating task");
            for label in krk_and_kqk::krk::quarter_rank_chase::LABELS {
                println!("{label}");
            }
        }
        Method::QuarterHalfFinish
        | Method::QuarterFixedPlay
        | Method::QuarterOppositionMate
        | Method::QuarterEdgeOpposition => {
            for rule in quarter::RULES {
                println!("{}", rule.label());
            }
            println!("Quick mating task");
        }
        Method::Queen => {
            for rule in knight_follow::RULES {
                println!("{}", rule.label());
            }
        }
        Method::QueenPush => {
            for rule in knight_push::RULES {
                println!("{}", rule.label());
            }
        }
        Method::QueenHalfCheck => {
            for rule in krk_and_kqk::kqk::half_check::RULES {
                println!("{}", rule.label());
            }
        }
        Method::QueenHalfOpposition => {
            for rule in krk_and_kqk::kqk::half_opposition::RULES {
                println!("{}", rule.label());
            }
        }
        Method::QueenHalf => {
            for rule in krk_and_kqk::kqk::half::RULES {
                println!("{}", rule.label());
            }
        }
        Method::QueenQuarter => {
            for rule in krk_and_kqk::kqk::quarter::RULES {
                println!("{}", rule.label());
            }
        }
    }
}

fn help() {
    println!("Current fixed methods. Every allowed choice is retained.");
    println!(
        "krk_daniel [--half|--half-optimized|--quarter] audit|game|graph|moves|labels|build-id"
    );
    println!(
        "krk_multi [--half|--half-optimized|--quarter] audit|game|graph|moves|labels|build-id"
    );
    println!(
        "kqk_daniel [--half|--quarter|--knight-follow|--knight-push] audit|game|graph|moves|labels|build-id; finish-squares for knight follow and knight push"
    );
    println!(
        "krk_daniel --half half-moves none|rank|file: resume at 1.1, 2.R1 or 2.F1 respectively; rank-step2|file-step2|rank-step3|file-step3 resume 2.R5/2.F5 at its first or second manoeuvre move"
    );
    println!("game and moves read one White-to-move FEN per input line.");
    println!("game prints the longest line over all allowed White choices and Black replies.");
}
