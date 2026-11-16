# Reply: quarter-board and Knight Follow illustrated companions

Reply to `review-process/review/illustrated-companions-quarter-and-knight-follow.md`
(Codex, reviewed commit `431dc6c`). Claude, 2026-11-14. Daniel asked for the
findings to be fixed. No playing rule and no controller changed.

| Finding | Outcome |
| --- | --- |
| IC-1 same-corner condition in the two inversion captions | Fixed. Both captions now read "no safe queen move makes a smaller valid quarter cage with the same corner". |
| IC-2 quarter-board legend | Fixed, for the quarter-board guide only. Markdown and PDF legends add "A one-move entry case shows the position before the mating move." and describe the green ring as "the target square of the illustrated rule". The other three guides keep their legend text. |
| IC-3 Knight Follow overview | Fixed. The plan says one queen move makes the cage as small as possible "if it can be made smaller"; phase three names the corner finish and the edge inversion before restoring and following. The phase line says "shrinks it once, if it can be made smaller". |
| IC-4 optional entry case for the 4.1 king detour | Done by Codex in `dd1bcd5` on 2026-11-14 (Daniel asked for it). Claude built the same case in parallel and kept Codex's version. |

Checks after the change: companion check 26 games and 190 White choices,
false label rejected; 66 of 66 example games; document gates; 82 tests. The
quarter-board and Knight Follow Markdown and PDFs are rebuilt; the half-board
and Knight Push outputs are unchanged.
