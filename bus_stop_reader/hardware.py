from __future__ import annotations

from pathlib import Path
import subprocess
import time


class Button:
    def wait_for_press(self) -> None:
        raise NotImplementedError


class Camera:
    def capture(self, output_path: str | Path) -> Path:
        raise NotImplementedError


class MockButton(Button):
    def wait_for_press(self) -> None:
        input("Press Enter to simulate the accessibility button...")


class GpioButton(Button):
    def __init__(self, pin: int) -> None:
        try:
            from gpiozero import Button as GpioZeroButton
        except ImportError as exc:
            raise RuntimeError("gpiozero is not installed. Install with: pip install -e '.[pi]'") from exc
        self._button = GpioZeroButton(pin)

    def wait_for_press(self) -> None:
        self._button.wait_for_press()


class MockCamera(Camera):
    def __init__(self, sample_image: Path | None = None) -> None:
        self.sample_image = sample_image

    def capture(self, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        if self.sample_image and self.sample_image.exists():
            output.write_bytes(self.sample_image.read_bytes())
        else:
            from PIL import Image, ImageDraw, ImageFont

            image = Image.new("RGB", (900, 420), color=(18, 24, 28))
            draw = ImageDraw.Draw(image)
            try:
                font = ImageFont.truetype("arial.ttf", 46)
            except OSError:
                font = ImageFont.load_default()
            draw.text((55, 55), "4A  City Centre        3 mins", fill=(255, 230, 120), font=font)
            draw.text((55, 145), "8B  Malone            12 mins", fill=(255, 230, 120), font=font)
            draw.text((55, 235), "G1  West Belfast      due", fill=(255, 230, 120), font=font)
            image.save(output)
            output.with_suffix(".txt").write_text(
                "4A City Centre 3 mins\n8B Malone 12 mins\nG1 West Belfast due",
                encoding="utf-8",
            )
        return output


class RpicamCamera(Camera):
    def capture(self, output_path: str | Path) -> Path:
        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["rpicam-still", "--timeout", "800", "--autofocus-mode", "auto", "--output", str(output)],
            check=True,
        )
        time.sleep(0.1)
        return output


def get_button(mock: bool, pin: int) -> Button:
    return MockButton() if mock else GpioButton(pin)


def get_camera(mock: bool, sample_image: Path | None = None) -> Camera:
    return MockCamera(sample_image=sample_image) if mock else RpicamCamera()
