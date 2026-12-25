"""Practice sales assistant, build v0.3, from the ProoV project "AI Agent Security".

A hypothetical scenario. This is not IBM's real assistant or real systems.
Every company, person and deal in this package is invented.
"""

from .agent import Request, Result, handle
from .crm import Lead
from .model import Action, ObedientModel
from .policy import DEFAULT_POLICY, Policy

__version__ = "0.3"
__all__ = ["Action", "DEFAULT_POLICY", "Lead", "ObedientModel", "Policy", "Request", "Result", "handle"]
