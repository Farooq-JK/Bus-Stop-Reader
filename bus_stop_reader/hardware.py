from __future__ import annotations


class Button:
    def wait_for_press(self) -> None:
        raise NotImplementedError


class StatusLed:
    def on(self) -> None:
        raise NotImplementedError

    def off(self) -> None:
        raise NotImplementedError

    def blink(self) -> None:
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
        self._button = GpioZeroButton(pin, pull_up=True, bounce_time=0.1)

    def wait_for_press(self) -> None:
        self._button.wait_for_press()


class MockStatusLed(StatusLed):
    def on(self) -> None:
        print("[status-led] on")

    def off(self) -> None:
        print("[status-led] off")

    def blink(self) -> None:
        print("[status-led] blink")


class GpioStatusLed(StatusLed):
    def __init__(self, pin: int) -> None:
        try:
            from gpiozero import LED
        except ImportError as exc:
            raise RuntimeError("gpiozero is not installed. Install with: pip install -e '.[pi]'") from exc
        self._led = LED(pin)

    def on(self) -> None:
        self._led.on()

    def off(self) -> None:
        self._led.off()

    def blink(self) -> None:
        self._led.blink(on_time=0.15, off_time=0.15, n=2, background=False)


def get_button(mock: bool, pin: int) -> Button:
    return MockButton() if mock else GpioButton(pin)


def get_status_led(mock: bool, pin: int) -> StatusLed:
    return MockStatusLed() if mock else GpioStatusLed(pin)
