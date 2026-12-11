#!/usr/bin/env python3
"""List customers within a given distance of the Dublin office."""

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import asin, cos, isfinite, radians, sin, sqrt
from pathlib import Path

DEFAULT_LIMIT_KM = 100
DEFAULT_CUSTOMER_FILE = Path(__file__).resolve().parents[1] / "data" / "gistfile1.txt"
OFFICE_LATITUDE = radians(53.339428)
OFFICE_LONGITUDE = radians(-6.257664)
EARTH_RADIUS_KM = 6371


@dataclass(frozen=True)
class Invitation:
    user_id: int
    name: str


def _coordinate(customer: Mapping[str, object], field: str, maximum: int) -> float:
    value = customer.get(field)
    error = f"{field} must be a number between {-maximum} and {maximum}"
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(error)
    try:
        degrees = float(value)
    except (ValueError, OverflowError):
        raise ValueError(error) from None
    if not -maximum <= degrees <= maximum:
        raise ValueError(error)
    return radians(degrees)


def within_limit(customer: Mapping[str, object], limit: float) -> bool:
    """Return whether the great-circle distance is at most `limit` km."""
    latitude = _coordinate(customer, "latitude", 90)
    longitude = _coordinate(customer, "longitude", 180)
    dlat = latitude - OFFICE_LATITUDE
    dlon = longitude - OFFICE_LONGITUDE
    a = sin(dlat / 2) ** 2 + cos(OFFICE_LATITUDE) * cos(latitude) * sin(dlon / 2) ** 2
    distance = 2 * EARTH_RADIUS_KM * asin(sqrt(min(1.0, a)))
    return distance <= limit


def _matching_invitation(line: str, limit: float) -> Invitation | None:
    try:
        customer = json.loads(line)
    except (ValueError, RecursionError):
        raise ValueError("expected a valid JSON object") from None
    if not isinstance(customer, dict):
        raise ValueError("expected a JSON object")

    user_id = customer.get("user_id")
    if type(user_id) is not int:
        raise ValueError("user_id must be an integer")
    name = customer.get("name")
    if not isinstance(name, str) or not name.strip() or not name.isprintable():
        raise ValueError("name must be nonblank and contain only printable characters")

    if within_limit(customer, limit):
        return Invitation(user_id, name)
    return None


def run_filter(limit: float, filepath: str | Path) -> None:
    """Read the full file and print matching invitations in ascending ID order."""
    results: list[Invitation] = []
    with Path(filepath).open(encoding="utf-8") as input_file:
        for number, line in enumerate(input_file, start=1):
            try:
                invitation = _matching_invitation(line, limit)
            except ValueError as error:
                raise ValueError(f"line {number}: {error}") from None
            if invitation is not None:
                results.append(invitation)

    for result in sorted(results, key=lambda invitation: invitation.user_id):
        print(f"User ID: {result.user_id} Name : {result.name}")


def _parse_limit(value: str) -> float:
    error = "limit must be a finite, nonnegative number"
    try:
        limit = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError(error) from None
    if not isfinite(limit) or limit < 0:
        raise argparse.ArgumentTypeError(error)
    return limit


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "limit",
        nargs="?",
        type=_parse_limit,
        default=DEFAULT_LIMIT_KM,
        help="inclusive distance in kilometers (default: %(default)s)",
    )
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=DEFAULT_CUSTOMER_FILE,
        help="UTF-8 JSON Lines file (default: bundled sample data)",
    )
    args = parser.parse_args(argv)

    try:
        run_filter(args.limit, args.path)
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
    except UnicodeDecodeError:
        print("error: customer file must be valid UTF-8", file=sys.stderr)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
    else:
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
