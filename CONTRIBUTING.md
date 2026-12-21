# Contributing

Thanks for helping! Ground rules:

1. **Stdlib only.** Python 3.9+, no third-party packages (keeps installs trivial and the attack surface small).
2. **Human in the loop stays.** No change may let an agent submit, send, share or delete without the user's explicit approval.
3. **Truth only.** Agents must never invent experience, metrics, titles or dates.
4. **No personal data.** Enable the hook once: `git config core.hooksPath scripts/hooks`. Use fictional data (`seed_demo.py`) in examples.
5. **Tests pass** on macOS and Linux: `ACIP_TEST_FRESH=1 python3 tests/test_reliability.py`.

Workflow: fork → branch → small PR with a clear description and how you tested it.
