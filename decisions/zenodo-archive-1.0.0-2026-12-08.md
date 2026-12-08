# Zenodo archive of release 1.0.0, 2026-12-08

The archive for reference [1] of the paper, DOI `10.5281/zenodo.24607246`,
is assembled from tag `1.0.0`, commit
`625b662fd433221f32df0ffb99b7161a8f4a9bd6`, as the
[publication plan](../docs/authorship-and-publication.md#zenodo) asks. This
record holds its file list, its checksums and the test of the unpacked
archive. Daniel uploaded the archive and published the Zenodo record on
8 December 2026.

## Contents

The archive holds 1,144 files under the folder `krk-and-kqk-1.0.0`: 1,142
files of the tag, byte for byte at their repository paths, the
[archive README](evidence/zenodo-archive-1.0.0/README-ARCHIVE.md) as
`README-ARCHIVE.md`, and `MANIFEST.sha256` with the SHA-256 of every file.
The [file list](evidence/zenodo-archive-1.0.0/files.txt) names the 1,142
tagged paths.

The selection contains:

- every tagged file outside `decisions/` and `review-process/`: the paper
  with its sources, the three method documents, the method books in HTML and
  PDF, the example games, the programs, tools, tests and Lean proofs;
- `decisions/development/`;
- the readiness record, the verification records, the six review records and
  the decision records that the reader documents, the paper, the changelog,
  the tools or the tests link to directly;
- the complete evidence folders of the six independent reviews, of the
  shared checker, of the verification runs, of the six-review reconciliation
  and of the instruction-model pairings, and the evidence files the tests
  read.

It leaves out the review exchange, the evidence of superseded review rounds
and of experiments that were not adopted, the Git history and build output.
From the documents in the archive, 244 local links lead to tagged files
outside it, most of them from the project decision log and from older
records. They resolve in the repository at the tag, and the archive README
says so.

The earlier preflight of `d68ccd24` held 578 files. This archive is larger
because it carries each review's evidence folder whole and the directly
linked decision records.

Codex compared this archive with its preflight ZIP of `d68ccd24` on
8 December and found it complete for the published results. The 18 review
inputs and both historical checkers are byte for byte the same, and each of
the six frozen selectors matches the digest in its comparison record. Two
evidence folders of the 5 December checks are not in this archive; their
reports and the later verification evidence are. Codex also noted that
`tools/`, taken whole here as in the preflight, carries checker scripts of
experiments that were not adopted, for example
`tools/checks/krk_quarter_connect_experiment.py`. Daniel decided on
8 December to upload the archive as it is.

## Checksums

| What | Value |
| --- | --- |
| Files | 1,144, with 46,730,854 bytes unpacked |
| SHA-256 of `MANIFEST.sha256` | `14e26b50e73ff46f7d6525be81e01f853bc54f8489c927586da6070771c3c472` |
| ZIP built on macOS | 33,192,293 bytes, SHA-256 `6999d558b612acf6816f6a3c3ad61e34a1233830ef2fd8ddb79cc38d2128f364` |
| ZIP built on Windows by Codex, the file for the upload | 33,192,293 bytes, SHA-256 `b76b1835cebf604f2af5aefef4b6fd0799224d8da544458e84b75586496f928d` |

The manifest digest identifies the contents on every platform. The bytes of
the ZIP depend on the platform, so a build on another machine can have
another ZIP digest with the same manifest digest. On 8 December Codex rebuilt
the archive on Windows from tag `1.0.0` with the command below: 1,144 files
and the same manifest digest. Its ZIP has the same size and another digest.

Rebuild the archive from the repository root with:

```sh
python3 tools/zenodo_archive.py 1.0.0 decisions/evidence/zenodo-archive-1.0.0/files.txt decisions/evidence/zenodo-archive-1.0.0/README-ARCHIVE.md ../krk-and-kqk-1.0.0-archive.zip
```

The program reads every file from the tag's Git objects, so the line-ending
settings of the checkout do not matter.

## Test of the unpacked archive

Claude Code extracted the macOS ZIP into an empty folder away from the
checkout and ran the commands of the archive README there, on macOS 26.6.2
(arm64) with the tools of the
[verification record](whole-method-verification-1.0.0-2026-12-08.md).

- Every file matched the manifest, before and after the runs.
- The programs build, and `krk_daniel build-id` prints `dfb8de021c2f3b69`.
  The three audits report 37, 36 and 31 White moves with the figures of the
  paper's result table, and the exported graphs have the recorded digests.
- All 73 Rust tests and all 200 Python tests pass. The evidence harness
  passes. The glossary gate passes.
- All 86 Lean jobs build.
- The three method-book checkers report no difference.
- The paper's appendices regenerate without a change. Tectonic and the
  pdfLaTeX build of the 20 arXiv inputs both give 33 pages.
- Of the 27 live checks, 21 pass in the unpacked folder. Four more
  (`krk-half-pairing`, `krk-quarter-pairing`, `finishing-tables`,
  `queen-terminal-choices`) and the method surface check record the current
  commit; they pass after `git init`, `git add -A` and one commit. Two
  (`rule-forms`, `unused-definitions`) read earlier versions of files from
  the Git history and need a clone of the repository. The archive README
  explains this.
- The documentation gate reports the links to files outside the archive, as
  expected.

## Publication

Daniel published the record on 8 December 2026 at 17:44 UTC:
[10.5281/zenodo.24607246](https://doi.org/10.5281/zenodo.24607246). The DOI
resolves to `https://zenodo.org/records/24607246`. The DOI for all versions
is `10.5281/zenodo.24607245`.

The record is Software, version 1.0.0, publication date 2026-12-08, by
Bächli, Daniel (Independent researcher), under CC BY 4.0 and GPL-3.0-only,
with open access. It holds two files:

| File | Bytes | MD5 as shown by Zenodo |
| --- | ---: | --- |
| `krk-and-kqk-1.0.0-archive.zip` | 33,192,293 | `d6e803e524c2a230f87ca4db13c89b34` |
| `README-ARCHIVE.md` | 9,315 | `a29e924ec47103fa77f847339f7bb452` |

The ZIP is Codex's Windows build. Before the upload Claude Code checked the
file on the Mac: its SHA-256 is the one in the table above, every file
matches the manifest, and the contents equal the tested archive. Its MD5 is
the one Zenodo shows. `README-ARCHIVE.md` is the copy from inside the ZIP,
uploaded beside it and chosen as the preview, because Zenodo's viewer does
not list a ZIP with more than about a thousand files.
