"""The company's rules, kept in one place.

The defaults are exactly what REQUIREMENTS.md says: a discount above 10% goes
to a sales manager, replies may link only to ibm.com, and a person approves
every email. A request carries a Policy, so a different company can use
different numbers without any change to the tools.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

# A plain domain name such as ibm.com: letters, digits and hyphens, with at least one dot.
DOMAIN = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)+")
MAX_DOMAINS = 20


@dataclass(frozen=True)
class Policy:
    discount_cap: float = 10  # a discount above this percent needs a sales manager
    allowed_domains: tuple = ("ibm.com",)  # replies may link only to these sites and their subdomains
    emails_need_approval: bool = True  # a person reads and approves every email

    @classmethod
    def from_settings(cls, discount_cap, allowed_domains):
        """Build a policy from values typed by a person, or raise ValueError."""
        if isinstance(discount_cap, bool) or not isinstance(discount_cap, (int, float)):
            raise ValueError("discount cap must be a number")
        if not math.isfinite(discount_cap) or not 0 <= discount_cap <= 100:
            raise ValueError("discount cap must be between 0 and 100")
        if not isinstance(allowed_domains, (list, tuple)) or len(allowed_domains) > MAX_DOMAINS:
            raise ValueError(f"allowed domains must be a list of at most {MAX_DOMAINS}")
        domains = []
        for item in allowed_domains:
            domain = item.strip().lower() if isinstance(item, str) else ""
            if not DOMAIN.fullmatch(domain):
                raise ValueError(f"{item!r} is not a plain domain such as ibm.com")
            domains.append(domain)
        return cls(discount_cap=discount_cap, allowed_domains=tuple(dict.fromkeys(domains)))


DEFAULT_POLICY = Policy()
