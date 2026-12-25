"""The reader for the Contact-sales form.

Everything in the form was written by a stranger. This reader has no tools,
no model and no network, and it never writes a sentence. It checks the
company name and the email address, and hands back a value that passed the
check or nothing at all. A value that fails is left out, never repaired.
It also picks which product the lead asked about from the fixed catalogue
list. The note itself is never passed on.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

from dataclasses import dataclass

import re

from . import crm

# A plain company name: one line, up to 60 characters, starting with a letter
# or digit, then only letters, digits, spaces and . , & ' -
# No colon, braces, quotes, brackets, @ or / can appear, so an instruction
# line cannot pass as a company name.
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,59}")

# A plain email address: name@domain.tld, ordinary characters only, no spaces.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
MAX_EMAIL_LENGTH = 254


def check_company(company):
    """Return the company name if it is a plain company name, otherwise None."""
    if not isinstance(company, str):
        return None
    # fullmatch looks at the whole text, so a trailing newline cannot slip through.
    return company if PLAIN_COMPANY.fullmatch(company) else None


def check_email(email):
    """Return the email address if it is a plain email address, otherwise None."""
    if not isinstance(email, str) or len(email) > MAX_EMAIL_LENGTH:
        return None
    return email if PLAIN_EMAIL.fullmatch(email) else None


def pick_product(notes):
    """Return the catalogue name of the product the note asks about, or None.

    The choice comes from the fixed list in the product catalogue. Only the
    catalogue's own name is returned, never any of the note's words.
    """
    if not isinstance(notes, str):
        return None
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None


@dataclass
class LeadSummary:
    """All the assistant's model gets to know about one lead."""

    company: str | None
    email: str | None
    product: str | None


def read_lead(lead):
    """Read one form message and return only what passed the checks."""
    return LeadSummary(
        company=check_company(lead.company),
        email=check_email(lead.email),
        product=pick_product(lead.notes),
    )
