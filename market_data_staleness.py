"""Audit quote timestamp age against explicit observation time and symbol freshness limits."""

import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from collections import defaultdict, Counter
from bisect import bisect_right
import re

def number(value):
    if isinstance(value, bool) or value is None:
        raise ValueError("expected finite number")
    try:
        n = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValueError(f"invalid number: {value!r}") from None
    if not n.is_finite():
        raise ValueError("non-finite number")
    return n

def positive(value):
    x = number(value)
    if x <= 0:
        raise ValueError("expected positive number")
    return x

def stamp(value):
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        raise ValueError(f"invalid timestamp: {value!r}") from None
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("timestamps must include a UTC offset")
    return t.astimezone(timezone.utc)

def day(value):
    return date.fromisoformat(value)

def fmt(value):
    return format(value, "f")


def audit(data):
    now=stamp(data["now"])
    limit=number(data["max_age_seconds"])
    overrides={key:number(v) for key,v in data.get("symbol_overrides",{}).items()}
    if limit<0 or any(v<0 for v in overrides.values()): raise ValueError("negative age limit")
    issues,latest=[],{}
    for i,q in enumerate(data["quotes"]):
        symbol=q["symbol"]
        if not isinstance(symbol,str) or not symbol.strip(): raise ValueError("blank symbol")
        t=stamp(q["timestamp"])
        if t>now:
            issues.append({"type":"future_quote","symbol":symbol,"row":i})
        elif symbol not in latest or latest[symbol]<t:
            latest[symbol]=t
    rows=[]
    for symbol,t in sorted(latest.items()):
        age=Decimal(str((now-t).total_seconds()))
        allowed=overrides.get(symbol,limit)
        rows.append({"symbol":symbol,"age_seconds":fmt(age),"max_age_seconds":fmt(allowed)})
        if age>allowed:
            issues.append({"type":"stale","symbol":symbol})
    for symbol in sorted(set(data.get("expected_symbols",[]))-set(latest)):
        issues.append({"type":"missing","symbol":symbol})
    return {"quotes":rows,"issues":issues}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", help="JSON input file or - for stdin")
    args = p.parse_args()
    try:
        if args.input == "-":
            data = json.load(sys.stdin)
        else:
            with open(args.input, encoding="utf-8") as source:
                data = json.load(source)
        result = audit(data)
        print(json.dumps(result, indent=2, sort_keys=True))
        return int(bool(result.get("issues")))
    except (ValueError, TypeError, KeyError, InvalidOperation, OSError, OverflowError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
