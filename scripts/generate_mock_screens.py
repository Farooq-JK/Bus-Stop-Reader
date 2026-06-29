from __future__ import annotations

import argparse
import json
from pathlib import Path
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROUTES = [
    ("4A", "City Centre"),
    ("8B", "Malone"),
    ("G1", "West Belfast"),
    ("G2", "Titanic Quarter"),
    ("5A", "Newtownbreda"),
    ("10H", "Falls Road"),
    ("2A", "Antrim Road"),
    ("7A", "Four Winds"),
]


def generate(out: Path, count: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    labels = {"images": []}
    for index in range(count):
        rows = _sample_rows()
        condition = random.choice(["clean", "angle", "blur", "glare", "low_light"])
        image = _render_screen(rows, condition)
        file_name = f"mock_{index + 1:03d}_{condition}.png"
        image.save(out / file_name)
        (out / file_name).with_suffix(".txt").write_text(_rows_to_text(rows), encoding="utf-8")
        labels["images"].append(
            {
                "file": file_name,
                "conditions": [condition],
                "expected": [
                    {"route": route, "destination": destination, "due": _normalize_due(due)}
                    for route, destination, due in rows
                ],
            }
        )
    (out / "labels.json").write_text(json.dumps(labels, indent=2), encoding="utf-8")


def _sample_rows() -> list[tuple[str, str, str]]:
    due_options = ["due", "now", "2 mins", "3 mins", "7 mins", "12 mins", "18 mins"]
    return [(route, destination, random.choice(due_options)) for route, destination in random.sample(ROUTES, random.randint(3, 5))]


def _render_screen(rows: list[tuple[str, str, str]], condition: str) -> Image.Image:
    width, height = 1000, 430
    background = (14, 20, 24) if condition != "low_light" else (4, 7, 8)
    image = Image.new("RGB", (width, height), color=background)
    draw = ImageDraw.Draw(image)
    font = _font(46)
    small = _font(28)
    draw.text((40, 24), "Metro / Glider arrivals", fill=(150, 220, 230), font=small)
    y = 78
    for route, destination, due in rows:
        draw.text((58, y), f"{route:<4} {destination:<24} {due:>8}", fill=(255, 222, 96), font=font)
        y += 66

    if condition == "blur":
        image = image.filter(ImageFilter.GaussianBlur(radius=1.4))
    elif condition == "glare":
        overlay = Image.new("RGBA", image.size, (255, 255, 255, 0))
        glare = ImageDraw.Draw(overlay)
        glare.ellipse((520, -80, 1050, 310), fill=(255, 255, 255, 70))
        image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    elif condition == "angle":
        image = image.rotate(random.choice([-3, 3]), expand=True, fillcolor=(5, 8, 10)).resize((width, height))
    return image


def _font(size: int) -> ImageFont.ImageFont:
    for candidate in ("arial.ttf", "DejaVuSansMono.ttf", "consola.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _rows_to_text(rows: list[tuple[str, str, str]]) -> str:
    return "\n".join(f"{route} {destination} {due}" for route, destination, due in rows)


def _normalize_due(due: str) -> str:
    return due.replace("mins", "min")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate mock Belfast-style bus arrival screens.")
    parser.add_argument("--out", default="data/mock_screens", help="Output directory")
    parser.add_argument("--count", type=int, default=20, help="Number of mock images")
    args = parser.parse_args()
    generate(Path(args.out), args.count)


if __name__ == "__main__":
    main()
