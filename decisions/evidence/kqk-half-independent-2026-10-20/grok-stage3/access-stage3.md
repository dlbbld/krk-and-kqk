# Access, stage three

Addendum for the comparison. `access.md` and `access-stage2.md` were not edited. The independent selector, reading, measurement harness, logs, and results were copied and hashed before the author archive was opened. This note does not certify isolation.

## Model

The session prompt identifies the assistant as Grok 4.7, released by xAI. Tool metadata in this session labeled the model `grok-4.7-build`. That string was not checked with the provider.

## Date

The comparison was done on 2026-10-21. The machine was Windows, shell PowerShell 7. `cargo 1.96.1` and `rustc 1.96.1` were already installed. The release binary ran on Windows. Smart App Control did not block it. Ubuntu is installed under WSL and was not used.

## Snapshot taken before the archive was opened

Directory: `C:\temp\kqk-half-independent-snapshot-2026-10-21`

Manifest: `SNAPSHOT-SHA256.txt`, SHA-256 `19F3EA75A4CFEDB778CB0357C431AE5ED128621EF6B3F3528244561751997968`

The manifest was written at 2026-10-21 00:09:23 and says the zip had not been opened. Every copied file matched the workspace byte for byte (`mismatches 0`). The featured game was also written out from the saved summary as `featured-success.pgn`. The snapshot was not updated after the archive was opened.

Hashes recorded there, and unchanged from the measurement stage for the original four inputs:

| File | SHA-256 |
| --- | --- |
| `reading.md` | `4202940B9831DE987C115E59434E9AE350B89D62370E91927ACEFFD7E6DAF025` |
| `kqk_half_board.py` | `C77129A7E317573827ECEA71D06B94CE9DBB817FEACAF57030B06CFAF668BC1B` |
| `access.md` | `CFC00F4952C2851BC32759D4853C0F21771832922AA79C9A2D0A9B734B64AE2D` |
| `access-stage2.md` | `AA45AABB20E0A7A6A5A1AF68E794B646059F200CECB324E3D8200C8911533B13` |
| `measurement.md` | `737A7BFB3EEA61D968984A4F1D3BECA0D7D92F253FD4EF783F12CE5692EAA5F4` |
| `measure-summary.json` | `94E843109A876D2C02761AC81A5EE64C697A68A6F848C78D95CAF590B565F9E3` |
| `measure_kqk.py` | `39BB6AF6BA61621F6E576DEFD72D4B851A98B5DBBEDCC4FA8D1758294902DAB3` |
| `measure_kqk_v1.py` | `80C9AD29A2C02DE64B025B9E405DB7310455B0B90BDCFF3F45A8764CF7BD3508` |
| `measure-log-v2.txt` | `D8C5229A2BE567B94BAFD3204EF406FBC02A29B3DC6D8ECDEFFC99651C57936F` |

## New inputs

| Item | SHA-256 |
| --- | --- |
| `C:\temp\kqk-half-review-2026-10-20\03-compare.md` | `9065C9A616F5234158D66F73B72CA28717598BA454260247A0629DF0BC2573F8` |
| `C:\temp\kqk-half-review-2026-10-20\03-author-source.zip` | `D4C39A10B35A304C319578B2BE680007A0A5C4B6DB91D0938823F0A25341D1E4` |

The zip is 39373 bytes. It was extracted to `C:\temp\kqk-half-author-2026-10-21`. The package is `krk-and-kqk` 0.3.0, edition 2024. The controller compared is `src/kqk/half.rs`, SHA-256 `FD1E7FC10C911E26CA487289A83306D8F9FF5C0274E6A05C119C4D47F04B154E`. The CLI is `kqk_daniel --half`. Its source `src/bin/kqk_daniel.rs` is SHA-256 `4A97B2E4CFE6B05D476806D8C73237E8805D7E093AB87E2935D84F7B55824A6F`.

The remaining extracted files were hashed and left unmodified. Their hashes:

| File | SHA-256 |
| --- | --- |
| `Cargo.toml` | `DA241E78B99739737B0FDC020BA6A335EDEDBB41BE6E7AF2427C427D863F18B3` |
| `Cargo.lock` | `2B191D6881239D7E43240286D82F2363A7F914AD52A9CAAF4706ADA6476976E6` |
| `src/lib.rs` | `7EFFF89CB61873D1C00099BECBA95A07A31E181B1B2F523E260D625266CFD318` |
| `src/board.rs` | `8B421591232F9AC8CBC2DF145A0F0554B4BD924D3FA59080F8DD11251582B3CC` |
| `src/core.rs` | `D286161A3520AA28B2142EEBB778891F19244CD8CF8E73DE717B73246426D8C5` |
| `src/kqk.rs` | `49CBBCEC9F9A7BA2891E97ED742F9CC1B18C058EA574E0917673E6180C939E93` |
| `src/kqk/position.rs` | `B70EE6CCA4A6CE7379C6EBAF46AECC98AA91D0945337D907B4458CC1DEC0BE32` |
| `src/kqk/geometry.rs` | `8F657B9B5A451AEC0C10F2F414613F24FDD35FF551E93CE3495BAF96D40DE07D` |
| `src/kqk/cage_knight.rs` | `542403BC57A8303A0B716CC594AD263E678D8991E8BBCF947AFC9A86DD49132F` |
| `src/kqk/quarter.rs` | `B80C071F35AC157AF497CCD8297A046D62E74235A60670900473CD37F413C1E7` |
| `src/krk.rs` | `000FD24CA21E41CF9CA5FF47478C3DE62004836157176E4F05E6EB336AF0E7AB` |
| `src/krk/half.rs` | `34E92ACED331461A37964A0F6F1343EAA8DA004B457AA1BF533EA47BB749A649` |
| `src/krk/quarter.rs` | `C7B6832777262DA41DB8A32FD76AA712745DD37C51C0AED3B69FAF717DC16B2B` |
| `src/krk/half_one_strip.rs` | `C9CAF9EAD5587BDFE74070125E8BB5106CE674A9385CB10CBBC9178284334766` |
| `src/bin/support/cli.rs` | `BFD2E35B2441B17448A5B78C96F410F5A0A32861BFA18B2D093149C5E7F201DF` |
| `src/bin/support/measurement.rs` | `7527029763BA7EB8D1BE057CCCBE309A29B0C78CF1BEEACEF95ADDA313EF38E2` |
| `src/bin/krk_daniel.rs` | `E43A84CB56FAE104634EEA179F92AAB22D2022699C017B393563D31B60ED213D` |
| `src/bin/krk_multi.rs` | `A7D4028DFE7D9A7AFFF54E844A6BB301B55AF45CE77911579634A8786FBD394C` |
| `src/bin/krk_one_strip_experiment.rs` | `2A71402CABD070C828CA774BAEC244D56E2EFA065D0C576F1F101AD1C9ADD2EA` |

`cage_knight.rs`, `quarter.rs`, and the KRK modules were hashed because they are in the archive. Their play was not compared. `measurement.rs` was read because `kqk_daniel --half audit` and `graph` are implemented there.

## Tools and commands

- `read_file` and `grep` on `03-compare.md`, the frozen selector and reading, the instruction text already used in stage one, and the author files `half.rs`, `cli.rs`, `measurement.rs`, `board.rs`, `position.rs`, `geometry.rs`, and `lib.rs`.
- `cargo build --release --bins` in `C:\temp\kqk-half-author-2026-10-21`, with `CARGO_TARGET_DIR` set to that tree's `target` directory. Finished in 14.11 seconds, exit 0.
- `kqk_daniel.exe --half build-id`, `moves`, `audit`, `game`, and `graph`.
- The graph was saved as `C:\temp\kqk-half-compare-work\author-half-graph.tsv` (71897208 bytes).
- `C:\temp\kqk-half-compare-work\compare_half.py`, SHA-256 `5ABA2FE1C9F1B62842171A856CA968EFFB136F04A2817412A8F168D92FF22BC1`, paired the graph with `select_moves`. Summary: `compare-summary.json`, SHA-256 `6F0E2B05C1D89CB627C46BE2C9C6D99D21FF8817EA57616AF869ECCE4BA5A9FA`.
- `C:\temp\kqk-half-compare-work\probe_latent.py`, SHA-256 `F06C422D7C11B1AD6137DC765A04D020610B6EE753944ECF119E177C8066384B`, counted approach-square formula disagreements. It does not select moves for the author; the author moves come from the graph and the CLI.

Python 3.12.10 and python-chess 1.11.2 were the same installation as in the earlier stages. The comparison imported the frozen selector. It did not change it.

The skill body `C:\Users\danie\.grok\bundled\skills\long-running-background-tasks\SKILL.md` was read before the release build. No web search, no browser, and no MCP tool. The global and workspace memory indexes were empty.

## Trace

The session trace, including this stage's tool calls, is at:

`C:\Users\danie\.grok\sessions\C%3A%5Ctemp%5Cgrok-kqk-half-board\01a15af0-a614-7303-93fa-c1b161740bb3`

Compaction segments under that directory were not modified.

## Other input

The user message was the two paths `03-author-source.zip` and `03-compare.md`. There was no author explanation beyond the source in the zip. The zip comment in `half.rs` names `docs/methods/kqk-half-board-method.md`, and that document is not in the archive. It was not opened.
