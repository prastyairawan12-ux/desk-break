#!/usr/bin/env python3
"""Seven-Day Desk-Break Plan — make.fun bounty entry.

Writes the entry text (a one-day-at-a-time, seven-day desk-break plan)
to /output/entry.txt as UTF-8, with no trailing newline.

Pipeline:
  1. Gate check — the entry must be between MIN_LENGTH and MAX_LENGTH
     characters (inclusive), per the bounty rules.
  2. Write — create /output if needed and write the exact entry text.
  3. Verify after write — re-read the file and confirm it matches the
     expected text, byte length, and SHA-256 digest, so a truncated or
     corrupted write is caught here instead of at submission time.

The entry text itself is a constant and must not be edited: any change
would produce a different submission than the one that was approved.
"""

import hashlib
from pathlib import Path

ENTRY_TEXT = (
    "Day 1: set a timer, stretch neck and shoulders hourly. "
    "Day 2: eat lunch away from the desk. "
    "Day 3: twenty squats before each coffee. "
    "Day 4: work from a cafe for one hour. "
    "Day 5: eyes off screen, stare out the window 20 seconds every 20 minutes. "
    "Day 6: a long walk, no podcasts, just birds. "
    "Day 7: total rest day, desk stays empty."
)

OUTPUT_PATH = Path("/output/entry.txt")
MIN_LENGTH = 1
MAX_LENGTH = 1000


def check_gate(text: str, *, minimum: int = MIN_LENGTH, maximum: int = MAX_LENGTH) -> int:
    """Return the character count if ``text`` passes the gate, else raise.

    Raises SystemExit with a message naming the actual length, the gate,
    and which side of the gate was violated, so a failure tells you
    exactly what to fix (shorten the text vs. lengthen it).
    """
    length = len(text)
    if length < minimum:
        raise SystemExit(
            f"entry too short: {length} characters, "
            f"below the minimum of {minimum} characters"
        )
    if length > maximum:
        raise SystemExit(
            f"entry too long: {length} characters, "
            f"above the maximum of {maximum} characters"
        )
    return length


def sha256_hex(data: bytes) -> str:
    """Return the hex SHA-256 digest of ``data``."""
    return hashlib.sha256(data).hexdigest()


def verify_written(path: Path, expected_text: str) -> tuple[int, int, str]:
    """Re-read ``path`` and verify it is byte-identical to ``expected_text``.

    Checks, in order: the decoded text matches exactly, the file's byte
    length matches the UTF-8 encoding of the expected text, and the
    SHA-256 digest matches. Returns (character count, byte size, digest).

    Raises SystemExit naming the exact mismatch found, so a failure
    distinguishes a wrong text from a truncation from an encoding issue.
    """
    raw = path.read_bytes()
    expected_raw = expected_text.encode("utf-8")

    if raw != expected_raw:
        decoded = raw.decode("utf-8", errors="replace")
        if decoded != expected_text:
            raise SystemExit(
                "verify-after-write failed: file text differs from the "
                f"expected entry (got {len(decoded)} chars, "
                f"expected {len(expected_text)} chars)"
            )
        raise SystemExit(
            "verify-after-write failed: file bytes differ from the "
            f"UTF-8 encoding of the expected entry "
            f"(got {len(raw)} bytes, expected {len(expected_raw)} bytes)"
        )

    return len(expected_text), len(raw), sha256_hex(raw)


def main() -> None:
    char_count = check_gate(ENTRY_TEXT)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(ENTRY_TEXT, encoding="utf-8")

    verified_chars, byte_size, digest = verify_written(OUTPUT_PATH, ENTRY_TEXT)

    print(
        f"Wrote {OUTPUT_PATH}: {verified_chars} characters "
        f"(gate {MIN_LENGTH}-{MAX_LENGTH}), {byte_size} bytes, "
        f"sha256 {digest}"
    )


if __name__ == "__main__":
    main()
