//! Take the goal test and the backward search from the project's own checker,
//! tools/checks/kbbk_bishops_only.rs, so that neither is written a second time.
use std::{env, fs, path::Path};

fn main() {
    let source = "../../../tools/checks/kbbk_bishops_only.rs";
    println!("cargo:rerun-if-changed={source}");
    // An included file may not start with `//!` lines.
    let text = fs::read_to_string(source).unwrap().replace("\r\n", "\n");
    let text: Vec<String> = text.lines().map(|l| l.replacen("//!", "//", 1)).collect();
    fs::write(Path::new(&env::var("OUT_DIR").unwrap()).join("checker.rs"), text.join("\n")).unwrap();
}
