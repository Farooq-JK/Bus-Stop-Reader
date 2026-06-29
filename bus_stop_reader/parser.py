from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Iterable


ROUTE_PATTERN = r"(?:G\d|[A-Z]?\d{1,3}[A-Z]?)"
MINUTE_PATTERN = r"(?:(?:due\s*)?now|due|(?:\d{1,2})\s*(?:min|mins|minutes?)|(?:\d{1,2}:\d{2})|delayed|cancelled)"
ROW_PATTERN = re.compile(
    rf"^\s*(?P<route>{ROUTE_PATTERN})\s+(?P<body>.+?)\s+(?P<due>{MINUTE_PATTERN})\s*$",
    re.IGNORECASE,
)


@dataclass(slots=True)
class BusArrival:
    route: str
    destination: str
    due: str
    confidence: float | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_text(text: str) -> str:
    replacements = {"|": " ", "•": " ", "·": " ", "\t": " ", "mins.": "mins", "min.": "min"}
    normalized = text
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)
    normalized = re.sub(r"[ ]{2,}", " ", normalized)
    normalized = re.sub(r"\n{2,}", "\n", normalized)
    return normalized.strip()


def parse_arrivals(raw_text: str) -> list[BusArrival]:
    text = normalize_text(raw_text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    arrivals = []
    for line in lines:
        parsed = _parse_line(line)
        if parsed:
            arrivals.append(parsed)
    return arrivals or _parse_wrapped_lines(lines)


def format_for_speech(arrivals: list[BusArrival]) -> str:
    if not arrivals:
        return "Sorry, I could not read the bus display clearly."
    return " ".join(
        f"Route {arrival.route} to {arrival.destination}, {arrival.due}."
        for arrival in arrivals[:5]
    )


def arrivals_to_json(arrivals: list[BusArrival]) -> list[dict]:
    return [arrival.to_dict() for arrival in arrivals]


def _parse_line(line: str) -> BusArrival | None:
    cleaned = _clean_common_ocr_errors(line)
    match = ROW_PATTERN.match(cleaned)
    if not match:
        return None
    destination = _clean_destination(match.group("body"))
    if not destination:
        return None
    return BusArrival(
        route=match.group("route").upper(),
        destination=destination,
        due=_normalize_due(match.group("due")),
    )


def _parse_wrapped_lines(lines: Iterable[str]) -> list[BusArrival]:
    tokens = [line.strip() for line in lines if line.strip()]
    arrivals = []
    i = 0
    while i < len(tokens):
        if re.match(rf"^{ROUTE_PATTERN}$", tokens[i], re.IGNORECASE) and i + 2 < len(tokens):
            due = _normalize_due(tokens[i + 2])
            if re.fullmatch(MINUTE_PATTERN, due, re.IGNORECASE):
                arrivals.append(BusArrival(tokens[i].upper(), _clean_destination(tokens[i + 1]), due))
                i += 3
                continue
        i += 1
    return arrivals


def _normalize_due(value: str) -> str:
    due = value.strip().lower()
    due = due.replace("minutes", "min").replace("minute", "min")
    due = re.sub(r"\s+", " ", due)
    if due in {"now", "due now"}:
        return "now"
    if re.fullmatch(r"\d{1,2}\s*mins?", due):
        return f"{re.match(r'\d{1,2}', due).group(0)} min"
    return due


def _clean_destination(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip(" -:.,")).title()


def _clean_common_ocr_errors(line: str) -> str:
    cleaned = line.strip()
    cleaned = re.sub(r"\bMlN\b", "MIN", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bDUEE\b", "DUE", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\bClTY\b", "CITY", cleaned, flags=re.IGNORECASE)
    return cleaned
