# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""V2 adds an independent bare-token collision check, leaving v1 unchanged."""

from .names import NameGuard, normalize, within_two


class NameGuardV2(NameGuard):
    def safe(self, candidate):
        if not super().safe(candidate):
            return False
        token = normalize(candidate.split()[-1])
        for length in range(len(token) - 2, len(token) + 3):
            if any(within_two(token, blocked) for blocked in self.by_length[length]):
                return False
        return True
