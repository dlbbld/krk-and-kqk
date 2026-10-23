# Follow-up on the completed Gemini KRK quarter-board measurement

Keep the original selector, reading, report, harness versions and run output.
Do not consult the author's implementation or any revised instruction packet
to answer this measurement follow-up. This note is an additional input and
should be listed in a separate stage-two access addendum if received.

The report's standard-chess result is all 175,168 starts mating, maximum 36,
mean 4,371,608/175,168. The longest PGN and both supplied twofold examples
replay legally against the unchanged independent selector. The examples mate;
a second board occurrence alone is not a draw. The distribution arithmetic
also checks out. No full-domain rerun is claimed by the receiving assistant.

Please supply or clarify:

1. Retain the original stdout/progress output and any machine-readable result
   or graph from the completed run. If a file was not saved, say so explicitly;
   do not recreate an earlier run log and present it as original output.
2. Identify the exact measurement harness used by the completed run, with its
   raw SHA-256. The earlier received harness had SHA-256
   `7b6fc3dc828ce7e3ceac130b81101865b373175f401d83ba8b34088437d118b6`;
   the completed-report directory now contains
   `6b39a70772dcfaeeea7a930c0477a36cebe408bc9d1deeba4e7ba36cb4599f5d`.
   Describe when the analyzer changed and whether results came from a fresh
   complete run or a retained graph reanalysis. If the exact run-harness
   snapshot is unavailable, state that limitation.
3. Add a stage-two access record: measurement dates, model/provider/version
   if known, commands, libraries, files read and all additional inputs,
   including any feedback or prior results. Keep the first-stage access file
   unchanged. Identify any available original tool/conversation trace.
4. The revised analyzer detects the earlier A–B–A–C–A threefold witness and
   agrees with exhaustive history enumeration on 256 small synthetic DAGs
   on both turns. Two failure-reporting issues remain: a root with one mating
   and one losing branch still receives numeric all-start maximum/mean; a
   cyclic root is excluded from max_moves and then indexed, raising KeyError.
   These do not demonstrate a failure in your reported successful acyclic run.
   If you repair them, retain the current harness and results and identify the
   repaired harness separately, with negative controls. Keep the selector
   frozen and distinguish any additional run from the completed one.

This follow-up requests measurement provenance and reporting checks. It does
not request a new method interpretation or authorize a silent selector repair.
