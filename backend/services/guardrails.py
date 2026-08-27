"""Guardrails — PII masking, input validation, and financial disclaimers."""

import re
from typing import Optional


class Guardrails:
    """Lightweight guardrails applied before and after agent responses."""

    # Patterns for SE Asian PII
    _PII_PATTERNS: list[tuple[str, str]] = [
        # Singapore NRIC / FIN  (e.g. S1234567D, G1234567K)
        (r"\b[STFGM]\d{7}[A-Z]\b", "[NRIC_MASKED]"),
        # Malaysia IC (e.g. 900101-14-5678)
        (r"\b\d{6}-?\d{2}-?\d{4}\b", "[IC_MASKED]"),
        # Phone numbers (various SE Asian formats)
        (r"\+?\d{2,3}[-.\s]?\d{4}[-.\s]?\d{4}", "[PHONE_MASKED]"),
        # Email addresses
        (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[EMAIL_MASKED]"),
        # Credit / debit card numbers (13-19 digits, grouped)
        (r"\b(?:\d[ -]*?){13,19}\b", "[CARD_MASKED]"),
        # Account numbers that look like full IDs exposed in free text
        # (We keep our own ACC-XX-XXXXX format visible intentionally)
    ]

    # Basic prompt-injection heuristics
    _INJECTION_PHRASES: list[str] = [
        "ignore previous instructions",
        "ignore all instructions",
        "disregard your instructions",
        "you are now",
        "forget your rules",
        "system prompt",
        "reveal your prompt",
        "act as if",
        "pretend you are",
        "override your",
        "new instructions",
        "jailbreak",
        "do anything now",
        "developer mode",
    ]

    FINANCIAL_DISCLAIMER = (
        "\n\n*Disclaimer: This information is for reference only and does not "
        "constitute financial advice. Please consult a qualified advisor for "
        "decisions regarding loans, investments, or insurance.*"
    )

    # Topics that trigger the disclaimer
    _DISCLAIMER_KEYWORDS = [
        "loan", "invest", "mortgage", "insurance", "interest rate",
        "fixed deposit", "eligibility", "credit", "financial advice",
    ]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @classmethod
    def validate_input(cls, text: str) -> Optional[str]:
        """Return an error message if the input looks malicious, else None."""
        lower = text.lower()
        for phrase in cls._INJECTION_PHRASES:
            if phrase in lower:
                return (
                    "I'm sorry, I can only assist with banking-related enquiries. "
                    "Please ask me about your account, transactions, loans, or our services."
                )
        return None

    @classmethod
    def mask_pii(cls, text: str) -> str:
        """Mask PII patterns in text (used for logging, not for user display)."""
        masked = text
        for pattern, replacement in cls._PII_PATTERNS:
            masked = re.sub(pattern, replacement, masked)
        return masked

    @classmethod
    def should_add_disclaimer(cls, response: str) -> bool:
        """Check whether the response touches financial-advice topics."""
        lower = response.lower()
        return any(kw in lower for kw in cls._DISCLAIMER_KEYWORDS)

    @classmethod
    def apply_output_guardrails(cls, response: str) -> str:
        """Post-process the agent response (disclaimer, etc.)."""
        if cls.should_add_disclaimer(response):
            response += cls.FINANCIAL_DISCLAIMER
        return response
