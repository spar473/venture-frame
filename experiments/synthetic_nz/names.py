# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules. This
# checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Conservative VEE name-only extraction. Contents never leave process memory."""

import contextlib
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from .config import CONFIG


def normalize(name: str) -> str:
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", name.casefold())
        if c.isalnum() and not unicodedata.combining(c)
    )


def within_two(a: str, b: str) -> bool:
    if abs(len(a) - len(b)) > 2:
        return False
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        row = [i]
        for j, cb in enumerate(b, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        if min(row) > 2:
            return False
        previous = row
    return previous[-1] <= 2


class NameGuard:
    def __init__(self, reference: Path):
        self.syllable_count = CONFIG["name_syllable_count"]
        if not reference.is_dir():
            raise ValueError("VEE reference clone is required for name safety")
        names: set[str] = set()

        def add(value):
            if isinstance(value, str) and 2 <= len(value) <= 150:
                cleaned = normalize(value)
                if cleaned:
                    names.add(cleaned)

        def walk(obj, name_field=False):
            if isinstance(obj, dict):
                for key, val in obj.items():
                    field = any(
                        t in key.lower() for t in ("name", "founder", "investor", "company")
                    ) and not key.lower().endswith(("_id", "_date", "_url", "_number", "_type"))
                    walk(val, field)
            elif isinstance(obj, list):
                for val in obj:
                    walk(val, name_field)
            elif name_field:
                add(obj)

        scanned = 0
        for path in sorted(reference.rglob("*")):
            if (
                ".git" in path.parts
                or path.name.lower().startswith("vcbench")
                or path.is_symlink()
                or not path.is_file()
            ):
                continue
            if path.suffix.lower() not in {
                ".json",
                ".md",
                ".csv",
                ".tsv",
                ".txt",
                ".py",
                ".js",
                ".ts",
                ".tsx",
                ".html",
                ".sql",
                ".yaml",
                ".yml",
            }:
                continue
            text = path.read_text(encoding="utf-8", errors="strict")
            scanned += 1
            if path.suffix.lower() == ".json":
                with contextlib.suppress(ValueError):
                    walk(json.loads(text))
            # Broad proper-name spans and component words overblock, including names in prose.
            for span in re.findall(
                r"\b[A-ZÀ-ÖØ-Þ][\wÀ-ž&'-]*(?:[ \t]+[A-ZÀ-ÖØ-Þ][\wÀ-ž&'-]*){0,5}", text
            ):
                add(span)
                for token in span.split():
                    add(token)
        self.by_length = defaultdict(list)
        for name in sorted(names):
            self.by_length[len(name)].append(name)
        self.size = len(names)
        self.scanned = scanned
        self.used: set[str] = set()
        self.regenerated = 0

    def safe(self, candidate: str) -> bool:
        value = normalize(candidate)
        if value in self.used:
            return False
        for length in range(len(value) - 2, len(value) + 3):
            for blocked in self.by_length[length]:
                if within_two(value, blocked):
                    return False
        return True

    def invent(self, rng, syllables: list[str], kind: str) -> str:
        while True:
            token = "".join(rng.choice(syllables, size=self.syllable_count))
            candidate = f"Synth{kind} {token.title()}"
            if self.safe(candidate):
                self.used.add(normalize(candidate))
                return candidate
            self.regenerated += 1
