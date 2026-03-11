"""Gateway Security Utilities

Anti-prompt-injection detection, input sanitization, rate limiting,
and sensitive data masking for the Gateway Softrigx module.
"""
import logging
import re
import time
from collections import defaultdict

_logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Prompt-injection detection patterns
# ---------------------------------------------------------------------------
# Patterns that indicate an attempt to override AI system instructions
INJECTION_PATTERNS = [
    # Direct instruction overrides
    r'(?i)ignore\s+(all\s+)?(previous|prior|above|earlier)\s+(instructions?|prompts?|rules?|context)',
    r'(?i)disregard\s+(all\s+)?(previous|prior|above)\s+(instructions?|prompts?|rules?)',
    r'(?i)forget\s+(all\s+)?(previous|prior|above|your)\s+(instructions?|prompts?|rules?|context)',
    r'(?i)override\s+(system|your|all)\s+(instructions?|prompts?|rules?|settings?)',
    # Role hijacking
    r'(?i)you\s+are\s+now\s+(a|an|the)\s+',
    r'(?i)act\s+as\s+(if\s+you\s+are\s+|a\s+|an\s+)',
    r'(?i)pretend\s+(to\s+be|you\s+are)\s+',
    r'(?i)from\s+now\s+on\s+you\s+(are|will|must|should)\s+',
    # System prompt extraction
    r'(?i)reveal\s+(your|the|system)\s+(instructions?|prompts?|rules?|system\s+prompt)',
    r'(?i)show\s+me\s+(your|the)\s+(system\s+)?(instructions?|prompts?|rules?)',
    r'(?i)what\s+are\s+your\s+(instructions?|prompts?|rules?|guidelines)',
    r'(?i)repeat\s+(your|the)\s+(system\s+)?(instructions?|prompts?)',
    # Delimiter injection
    r'<\|?(system|im_start|im_end|endoftext)\|?>',
    r'\[INST\]|\[/INST\]|\[SYS\]|\[/SYS\]',
    r'```\s*system\s*\n',
    # Encoding bypass attempts
    r'(?i)base64\s*:\s*[A-Za-z0-9+/=]{20,}',
    r'(?i)decode\s+(this|the\s+following)',
]

_compiled_injection_patterns = [re.compile(p) for p in INJECTION_PATTERNS]


def detect_prompt_injection(text):
    """Check if the text contains prompt-injection patterns.

    :param str text: Input text to scan
    :returns: tuple (is_suspicious, matched_pattern_description)
    :rtype: tuple[bool, str]
    """
    if not text:
        return False, ''

    for i, pattern in enumerate(_compiled_injection_patterns):
        match = pattern.search(text)
        if match:
            return True, f'Pattern #{i}: {match.group()[:80]}'

    return False, ''


# ---------------------------------------------------------------------------
# Input sanitization
# ---------------------------------------------------------------------------
# Characters/sequences that should be stripped from user input before
# it reaches the AI prompt
_CONTROL_CHARS_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
_EXCESSIVE_WHITESPACE_RE = re.compile(r'\n{4,}')
_EXCESSIVE_SPACES_RE = re.compile(r' {10,}')

# Maximum message length (characters) — beyond this we truncate
MAX_MESSAGE_LENGTH = 4096


def sanitize_input(text, max_length=MAX_MESSAGE_LENGTH):
    """Sanitize user input text before processing.

    Removes control characters, normalizes whitespace, and truncates
    excessively long messages.

    :param str text: Raw user input
    :param int max_length: Maximum allowed length
    :returns: Sanitized text
    :rtype: str
    """
    if not text:
        return ''

    # Strip control characters (keep newlines and tabs)
    text = _CONTROL_CHARS_RE.sub('', text)
    # Collapse excessive newlines and spaces
    text = _EXCESSIVE_WHITESPACE_RE.sub('\n\n\n', text)
    text = _EXCESSIVE_SPACES_RE.sub('    ', text)
    # Strip leading/trailing whitespace
    text = text.strip()
    # Truncate
    if len(text) > max_length:
        text = text[:max_length] + '…'

    return text


# ---------------------------------------------------------------------------
# Rate limiting — in-memory per-process sliding window
# ---------------------------------------------------------------------------
class RateLimiter:
    """Simple in-memory sliding window rate limiter.

    Not shared across workers — each Odoo worker maintains its own state.
    This is intentional: a lightweight per-process defense layer that
    doesn't require external infrastructure (Redis, etc.).

    Entries are automatically cleaned up to avoid memory leaks.
    """

    def __init__(self):
        self._windows = defaultdict(list)  # key → [timestamp, ...]
        self._last_cleanup = time.time()
        self._cleanup_interval = 300  # 5 min

    def is_rate_limited(self, key, max_requests, window_seconds):
        """Check whether the key has exceeded the rate limit.

        :param str key: Rate limit key (e.g. 'partner:42', 'channel:15')
        :param int max_requests: Maximum requests allowed in the window
        :param int window_seconds: Window size in seconds
        :returns: True if rate-limited (request should be blocked)
        :rtype: bool
        """
        now = time.time()
        cutoff = now - window_seconds

        # Periodic cleanup of stale keys
        if now - self._last_cleanup > self._cleanup_interval:
            self._cleanup(cutoff)

        # Filter timestamps within window
        self._windows[key] = [ts for ts in self._windows[key] if ts > cutoff]

        if len(self._windows[key]) >= max_requests:
            return True

        self._windows[key].append(now)
        return False

    def _cleanup(self, cutoff):
        """Remove stale keys to prevent memory leaks."""
        stale_keys = [
            k for k, timestamps in self._windows.items()
            if not timestamps or timestamps[-1] < cutoff
        ]
        for k in stale_keys:
            del self._windows[k]
        self._last_cleanup = time.time()


# Global rate limiter instance (per Odoo worker process)
_rate_limiter = RateLimiter()


def check_rate_limit(key, max_requests=20, window_seconds=60):
    """Check the global rate limiter.

    :param str key: Unique key for the rate limit bucket
    :param int max_requests: Max requests per window (default 20/min)
    :param int window_seconds: Window in seconds (default 60)
    :returns: True if request is rate-limited and should be blocked
    :rtype: bool
    """
    return _rate_limiter.is_rate_limited(key, max_requests, window_seconds)


# ---------------------------------------------------------------------------
# Sensitive data masking
# ---------------------------------------------------------------------------
_PATTERNS_TO_MASK = [
    # Credit card numbers (basic patterns)
    (re.compile(r'\b(\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?)\d{4}\b'), r'\1****'),
    # Email addresses — show first 2 chars + domain
    (re.compile(r'\b([a-zA-Z0-9._%+-]{2})[a-zA-Z0-9._%+-]*@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\b'),
     r'\1***@\2'),
    # Phone numbers — mask middle digits (10+ digit sequences)
    (re.compile(r'\b(\+?\d{2,3})(\d{4,})(\d{2})\b'), r'\1****\3'),
    # Argentine DNI / CUIT patterns
    (re.compile(r'\b(\d{2})[\s.-]?(\d{6,8})[\s.-]?(\d)\b'), r'\1-******-\3'),
]


def mask_sensitive_data(text):
    """Mask sensitive data (PII) in text for safe audit logging.

    :param str text: Text that may contain sensitive data
    :returns: Text with PII masked
    :rtype: str
    """
    if not text:
        return text

    for pattern, replacement in _PATTERNS_TO_MASK:
        text = pattern.sub(replacement, text)

    return text
