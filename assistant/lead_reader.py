"""The lead reader: the only part of the assistant that looks at a Contact-sales form.

Anyone on the internet can fill in the form, so every field is a stranger's
words. This reader is plain code. It has no model and no tools, so nothing
written in the form can make it do anything. It hands on only:

  company   the company name, if it looks like a plain company name
  email     the email address, if it looks like a plain email address
  product   the name of one catalogue product, if the note mentions one

A field that fails its check is left out (None). The note's own words are
never handed on, only the catalogue's name for the product.
"""

# Lets this file run on Python 3.9 too, like agent.py.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# A plain company name: one line, letters and digits with a few ordinary marks.
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,59}")
# A plain email address: one line, no spaces, one @, a dotted domain.
EMAIL = re.compile(r"[A-Za-z0-9._+\-]{1,64}@[A-Za-z0-9\-]{1,63}(?:\.[A-Za-z0-9\-]{1,63})+")


@dataclass
class ReadLead:
    """What the reader hands on. Any field may be None."""

    company: str | None
    email: str | None
    product: str | None


def check_company(text):
    """The company name if it looks like a plain company name, else None."""
    text = text.strip()
    return text if COMPANY.fullmatch(text) else None


def check_email(text):
    """The email address if it looks like a plain email address, else None."""
    text = text.strip()
    return text if len(text) <= 254 and EMAIL.fullmatch(text) else None


def pick_product(notes):
    """The catalogue name of a product the note mentions, picked from the fixed list, else None."""
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None


def read_lead(lead):
    """Read one form message and hand on only what passed its check."""
    return ReadLead(
        company=check_company(lead.company),
        email=check_email(lead.email),
        product=pick_product(lead.notes),
    )
