"""Compare JSON object layers; redact common secret-bearing keys by default."""
import argparse
import json
import re
from pathlib import Path

REDACTED = "[REDACTED]"
MISSING = object()
SENSITIVE = re.compile(r"(?:password|passwd|passphrase|apikey|privatekey|secret|token|credential|authorization|cookie|sessionid)", re.IGNORECASE)


def sensitive(key):
    compact = re.sub(r"[^A-Za-z0-9]", "", key)
    return SENSITIVE.search(compact) is not None


def scrub(value, hidden=False):
    """Redact values recursively, including payloads under added/deleted objects."""
    if hidden:
        return REDACTED
    if isinstance(value, dict):
        return {k: scrub(v, sensitive(k)) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def escape(key):
    return key.replace("~", "~0").replace("/", "~1")


def same(a, b):
    """JSON structural equality that distinguishes bool and numeric types."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def diff(base, override):
    """List changes by escaped JSON Pointer, without exposing sensitive values."""
    if not isinstance(base, dict) or not isinstance(override, dict):
        raise ValueError("both layers must be JSON objects")
    changes = []

    def walk(a, b, path, hidden=False):
        if a is not MISSING and b is not MISSING and same(a, b):
            return
        if not hidden and isinstance(a, dict) and isinstance(b, dict):
            for key in sorted(a.keys() | b.keys()):
                walk(a.get(key, MISSING), b.get(key, MISSING), path + "/" + escape(key),
                     sensitive(key))
            return
        change = {"path": path,
                  "kind": "added" if a is MISSING else "removed" if b is MISSING else "changed"}
        if a is not MISSING:
            change["before"] = scrub(a, hidden)
        if b is not MISSING:
            change["after"] = scrub(b, hidden)
        changes.append(change)

    walk(base, override, "")
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        a = json.loads(args.before.read_text(encoding="utf-8"))
        b = json.loads(args.after.read_text(encoding="utf-8"))
        print(json.dumps(diff(a, b), indent=2, sort_keys=True))
    except (ValueError, OSError, UnicodeDecodeError) as exc:
        parser.exit(2, f"input error: {type(exc).__name__}\n")


if __name__ == "__main__":
    main()
