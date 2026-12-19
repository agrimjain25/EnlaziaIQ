# Independent labelled evaluation set (requires a second reviewer)

The generated benchmarks check rule-contract behavior. They do not prove the rules match current official guidance. This harness accepts only cases explicitly marked as independently reviewed, with the reviewer and source clause recorded. Do not label cases from the engine output.

1. Copy `cases.template.json` to `cases.json`.
2. Ask a reviewer other than the rule author to label realistic synthetic profiles directly from the current official text. Record `label_status: "reviewed"`, the reviewer (name or initials), `source_clause`, `expect` (`eligible`, `not`, or `unknown`), and facts.
3. Include boundary values, exclusions, missing facts and state-specific cases. Target 30 or more cases across at least two reviewed packs.
4. Run `python -m backend.labelled_eval` offline. It refuses unreviewed or incomplete labels. Add `--with-gemini` to compare plain Gemini and Gemini with rule text (needs `GEMINI_API_KEY`; sends only synthetic facts).
5. Review every disagreement against the official source before using the results. Report false-eligible, false-ineligible, unknown errors and case counts; do not present the result as broad real-world accuracy.

The repository's template example is ignored. The current project has no independently reviewed benchmark cases, so there is no independent accuracy score yet.
