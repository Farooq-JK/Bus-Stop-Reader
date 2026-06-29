from __future__ import annotations

import subprocess


class SpeechEngine:
    def speak(self, text: str) -> None:
        raise NotImplementedError


class ConsoleSpeechEngine(SpeechEngine):
    def speak(self, text: str) -> None:
        print(f"[speech] {text}")


class PyttsxSpeechEngine(SpeechEngine):
    def __init__(self, rate: int = 165, volume: float = 1.0) -> None:
        try:
            import pyttsx3
        except ImportError as exc:
            raise RuntimeError("Install pyttsx3 with: pip install -e '.[pi]'") from exc
        self._engine = pyttsx3.init()
        self._engine.setProperty("rate", rate)
        self._engine.setProperty("volume", volume)

    def speak(self, text: str) -> None:
        self._engine.say(text)
        self._engine.runAndWait()


class EspeakSpeechEngine(SpeechEngine):
    def speak(self, text: str) -> None:
        subprocess.run(["espeak-ng", text], check=False)


def get_speech_engine(kind: str = "console", rate: int = 165, volume: float = 1.0) -> SpeechEngine:
    if kind == "console":
        return ConsoleSpeechEngine()
    if kind == "pyttsx3":
        return PyttsxSpeechEngine(rate, volume)
    if kind == "espeak":
        return EspeakSpeechEngine()
    raise ValueError(f"Unsupported speech engine: {kind}")
