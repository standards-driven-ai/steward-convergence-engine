"""Committing the steward's operational records in the group workspace as they are written.

The steward commits request-log events and messages as they occur (`guideline:reception-and-the-request-log`
§ The Request Log; `decision:2026-11-24-the-steward-commits-operational-records`). Only the paths written are committed,
on the branch of the checkout that holds them: the steward's side branch (`request_log_branches`). A commit that fails
is raised, naming what was written, so a written record is never left uncommitted in silence.

Effects: runs git in the checkout that holds the paths.
"""

import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

from convergence_engine_kernel.errors import KernelError

CommitRecords = Callable[[Sequence[Path], str], None]
_NO_STAGED_CHANGE = 0
_STAGED_CHANGE = 1


class RecordNotCommitted(KernelError):
    """A record was written but could not be committed; it stays in the working tree, to be committed by hand."""


def _git(checkout: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(checkout), *arguments], capture_output=True, text=True, check=False)


def commit_records(paths: Sequence[Path], message: str) -> None:
    """Commit exactly `paths` with `message`; nothing when they hold no change."""
    names = [str(path) for path in paths]
    checkout = next(directory for directory in (paths[0], *paths[0].parents) if directory.is_dir())

    def refused(step: str, done: subprocess.CompletedProcess[str]) -> RecordNotCommitted:
        return RecordNotCommitted(f"{', '.join(names)} written but not committed: git {step}: {done.stderr.strip() or done.stdout.strip()}")

    added = _git(checkout, "add", "--", *names)
    if added.returncode != 0:
        raise refused("add", added)
    staged = _git(checkout, "diff", "--cached", "--quiet", "--", *names)
    if staged.returncode == _NO_STAGED_CHANGE:
        return
    if staged.returncode != _STAGED_CHANGE:
        raise refused("diff", staged)
    committed = _git(checkout, "commit", "-q", "-m", message, "--", *names)
    if committed.returncode != 0:
        raise refused("commit", committed)
