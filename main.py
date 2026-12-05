"""Bitcoin Price Call v2 — one number, one case.

Writes a single 280-character-max forecast to $MAKEFUN_OUTPUT_DIR/entry.txt.
The forecast is assembled from verified market levels observed on 5 Dec 2026
and is fully deterministic: every run produces byte-identical output.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Forecast:
    """The single price call and the evidence behind it."""

    price_usd: int
    target_label: str
    low_flash: str
    low_prior_day: str
    flush_usd_billions: str
    base_level: str
    invalidation: str


CALL = Forecast(
    price_usd=46500,
    target_label="21:00 WIB 5 Dec",
    low_flash="$41,541",
    low_prior_day="$42,000",
    flush_usd_billions="$3.7B",
    base_level="$42k",
    invalidation="$42,000",
)


def assemble(call: Forecast) -> str:
    """Build the forecast text from the call's components."""
    price = f"${call.price_usd:,}"
    first = f"BTC {price} by {call.target_label}."
    second = (
        f"The {call.low_flash} flash low and Dec 4's {call.low_prior_day} wick "
        f"form a double bottom that held twice; the {call.flush_usd_billions} "
        f"liquidation cascade flushed forced sellers, so dip buyers defend "
        f"{call.base_level} and price grinds to {price}."
    )
    third = f"Invalidated below {call.invalidation}."
    return " ".join((first, second, third))


def validate(text: str) -> None:
    """Enforce the sealed scorer's gate: UTF-8, 1-280 chars, not blank."""
    encoded = text.encode("utf-8")
    decoded = encoded.decode("utf-8")
    assert decoded == text, "text must round-trip as UTF-8"
    assert 1 <= len(text) <= 280, f"length {len(text)} outside 1-280"
    assert text.strip(), "text must not be only whitespace"
    assert "$46,500" in text, "forecast must name the price"
    assert "21:00 WIB" in text, "forecast must name the target hour"
    assert "Invalidated below" in text, "forecast must state its invalidation"
    assert text.count("$46,500") == 2, "price must appear in call and case"


def resolve_output_dir() -> str:
    """The harness sets MAKEFUN_OUTPUT_DIR; fall back to ./output locally."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "output")


def main() -> int:
    text = assemble(CALL)
    validate(text)
    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote {len(text)} chars to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
