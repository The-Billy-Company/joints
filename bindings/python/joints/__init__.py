# Copyright (c) 2026 The Billy Company
"""Parse grammar folios and run structural queries through libjnt.

Banks own parsers, parsers own trees and queries. Use nested context managers
for explicit release. Strict parsing rejects repairs and partial trees so CI
checks cannot mistake recovery for understood source.
"""

from ._api import (
    Bank,
    Capture,
    ForeignPolicy,
    JointsError,
    Match,
    Node,
    ParseError,
    Parser,
    Query,
    Repair,
    Tree,
)

__version__ = "0.1.1"  # x-release-please-version
__all__ = [
    "Bank",
    "Parser",
    "Tree",
    "Node",
    "Query",
    "Capture",
    "ForeignPolicy",
    "Match",
    "JointsError",
    "ParseError",
    "Repair",
    "__version__",
]
