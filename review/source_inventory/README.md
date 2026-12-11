# YelpLens source text screening

Snapshot: `fd05ef6c46ef12e2935ec9dbaf3e13855d5aa80b`.

All 112 tracked Python source files were retrieved and checked against their Git blob identities. [Files 1–18](part_000.json) · [Files 19–36](part_018.json) · [Files 37–54](part_036.json) · [Files 55–72](part_054.json) · [Files 73–90](part_072.json) · [Files 91–108](part_090.json) · [Files 109–112](part_108.json).

This is lexical screening, not a complete semantic or security audit. Checkpoint and model deserialization must be limited to trusted, verified owner artifacts; one historical portfolio preparation script contains a fixed local path. These are review cues, not proof of defects. The separate notebook runner performs actual compilation and execution in an authorized Python environment. No private hosted compute was provisioned.
