"""Transcribe uploaded audio questions to text."""

import io
import os
import tempfile
import wave

import speech_recognition as sr

ALLOWED_EXTENSIONS = {"wav", "mp3", "m4a", "ogg", "webm", "flac", "mp4"}


def _wav_duration_seconds(wav_path):
    """Return duration of a WAV file in seconds."""
    with wave.open(wav_path, "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        if rate == 0:
            return 0
        return frames / float(rate)


def _to_wav_bytes(file_bytes, ext):
    """Convert audio bytes to WAV format for speech recognition."""
    if ext == "wav":
        return file_bytes

    try:
        from pydub import AudioSegment
        from pydub.utils import which
    except ImportError as exc:
        raise ValueError(
            "MP3/M4A support requires pydub. Run: pip install -r requirements.txt"
        ) from exc

    if not which("ffmpeg"):
        raise ValueError(
            f"MP3/M4A files need ffmpeg. Either:\n"
            f"  1. Install ffmpeg (Windows: winget install ffmpeg), OR\n"
            f"  2. Save your recording as WAV format instead of {ext.upper()}."
        )

    try:
        audio = AudioSegment.from_file(io.BytesIO(file_bytes), format=ext)
        if len(audio) < 500:
            raise ValueError(
                "Audio is too short. Record at least 2-3 seconds of clear speech."
            )
        wav_io = io.BytesIO()
        audio.export(wav_io, format="wav")
        return wav_io.getvalue()
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            f"Could not read .{ext} file. Try saving as WAV format."
        ) from exc


def transcribe_audio_file(file_storage):
    """
    Transcribe an uploaded audio file to text.
    Returns dict with text, filename, and suggested voice tone.
    """
    if not file_storage or not file_storage.filename:
        raise ValueError("No audio file uploaded.")

    filename = file_storage.filename
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "wav"

    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported format .{ext}. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    file_bytes = file_storage.read()
    if not file_bytes:
        raise ValueError("Audio file is empty.")

    if len(file_bytes) > 16 * 1024 * 1024:
        raise ValueError("Audio file too large. Maximum size is 16 MB.")

    wav_bytes = _to_wav_bytes(file_bytes, ext)
    wav_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(wav_bytes)
            wav_path = tmp.name

        duration = _wav_duration_seconds(wav_path)
        if duration < 0.5:
            raise ValueError(
                "Audio too short to transcribe. Record at least 2-3 seconds of speech."
            )

        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_path) as source:
            noise_duration = min(0.3, max(0.1, duration * 0.2))
            recognizer.adjust_for_ambient_noise(source, duration=noise_duration)
            audio_data = recognizer.record(source)

        try:
            text = recognizer.recognize_google(audio_data)
        except sr.UnknownValueError as exc:
            raise ValueError(
                "Could not understand the audio. Speak clearly in English, "
                "record 3+ seconds, and try WAV format."
            ) from exc
        except sr.RequestError as exc:
            raise ValueError(
                "Speech recognition needs internet. Check your connection and try again."
            ) from exc

        text = text.strip()
        if not text:
            raise ValueError("Transcription was empty. Please record a longer message.")

        return {
            "text": text,
            "filename": filename,
            "source": "audio_upload",
            "voice_tone": "hesitant",
        }
    finally:
        if wav_path and os.path.exists(wav_path):
            os.unlink(wav_path)
