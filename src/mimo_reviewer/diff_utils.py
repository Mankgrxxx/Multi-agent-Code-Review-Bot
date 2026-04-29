"""Helpers for parsing unified diffs into reviewable chunks."""
from __future__ import annotations

from dataclasses import dataclass

from unidiff import PatchSet


@dataclass
class FileChange:
    path: str
    is_new: bool
    is_deleted: bool
    added_lines: int
    removed_lines: int
    patch: str


def parse_diff(diff_text: str) -> list[FileChange]:
    """Parse a unified diff string into a list of FileChange records."""
    patch_set = PatchSet.from_string(diff_text)
    changes: list[FileChange] = []
    for patched_file in patch_set:
        added = sum(1 for h in patched_file for line in h if line.is_added)
        removed = sum(1 for h in patched_file for line in h if line.is_removed)
        changes.append(
            FileChange(
                path=patched_file.path,
                is_new=patched_file.is_added_file,
                is_deleted=patched_file.is_removed_file,
                added_lines=added,
                removed_lines=removed,
                patch=str(patched_file),
            )
        )
    return changes


def filter_reviewable(changes: list[FileChange], max_lines: int = 800) -> list[FileChange]:
    """Drop deleted files and oversized patches that are not worth sending to the LLM."""
    reviewable: list[FileChange] = []
    for change in changes:
        if change.is_deleted:
            continue
        if change.added_lines + change.removed_lines == 0:
            continue
        if change.added_lines + change.removed_lines > max_lines:
            continue
        reviewable.append(change)
    return reviewable
