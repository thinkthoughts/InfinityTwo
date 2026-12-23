# 002A independent mutants

Registered in `mutants.json` before any was run: file, exact text replaced, protocols run, predicted outcome and reason. Each runs on a scratch copy of the archive at its pin.

- 3SAT and pvnp: "caught" means a listed protocol exits non-zero.
- Primitive: its scripts exit 0 whatever they print, so "caught" means a FAIL line, or a lower pass count, absent from the unmutated run.

T01 runs the unmodified `run_protocol` function of 3SAT's Appendix H, taken from its source. T10 is also judged by comparing J's output with its published log.
