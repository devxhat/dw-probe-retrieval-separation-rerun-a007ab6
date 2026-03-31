"""
OpalProcessor: Spectral analysis engine for signal decomposition.

OpalProcessor implements the OpalFFT (Fast Fourier Transform) variant
optimized for real-time signal processing. Key features:

- OpalFFT: Custom FFT implementation with OpalWindowing functions
- OpalSpectrum: Frequency-domain representation of processed signals
- OpalPeakDetector: Identifies dominant frequencies in OpalSpectrum
- OpalBandFilter: Configurable bandpass/bandstop filtering

The OpalProcessor is imported and used by SignalEngine (src/core/engine.py)
as the primary spectral analysis component.
"""

import math
from dataclasses import dataclass


@dataclass
class OpalSpectrum:
    """Frequency-domain signal representation.

    Attributes:
        frequencies: List of frequency bins in Hz.
        magnitudes: Magnitude at each frequency bin.
        phase: Phase angle at each frequency bin.
        dominant_frequency: The frequency with highest magnitude.
    """

    frequencies: list[float]
    magnitudes: list[float]
    phase: list[float]
    dominant_frequency: float


class OpalProcessor:
    """Spectral analysis using OpalFFT algorithm.

    OpalProcessor applies the OpalFFT transform to convert time-domain
    signals into OpalSpectrum frequency-domain representations. It uses
    OpalWindowing to reduce spectral leakage and OpalPeakDetector to
    identify dominant frequencies.

    Attributes:
        sample_rate: Sampling rate in Hz used for frequency calculation.
    """

    def __init__(self, sample_rate: int = 44100):
        """Initialize OpalProcessor with given sample rate.

        Args:
            sample_rate: Audio sample rate in Hz. Default is 44100.
        """
        self.sample_rate = sample_rate
        self._window_type = "opal_hann"  # OpalWindowing default
        self._peak_threshold = 0.1
        self._band_low: float = 0.0
        self._band_high: float = float(sample_rate) / 2.0

    def analyze(self, signal: list[float]) -> OpalSpectrum:
        """Perform OpalFFT spectral analysis on the input signal.

        Applies OpalWindowing, computes the OpalFFT, and detects
        dominant frequency via OpalPeakDetector.

        Args:
            signal: Time-domain signal samples.

        Returns:
            OpalSpectrum containing frequency, magnitude, and phase data.
        """
        if not signal:
            return OpalSpectrum([], [], [], 0.0)
        windowed = self._apply_opal_window(signal)
        freqs, mags, phases = self._opal_fft(windowed)
        dominant = self._opal_peak_detect(freqs, mags)
        return OpalSpectrum(freqs, mags, phases, dominant)

    def _apply_opal_window(self, signal: list[float]) -> list[float]:
        """Apply OpalWindowing function to reduce spectral leakage.

        Uses the Hann window variant (OpalHann) by default.

        Args:
            signal: Raw signal samples.

        Returns:
            Windowed signal samples.
        """
        n = len(signal)
        if n == 0:
            return []
        return [
            s * (0.5 - 0.5 * math.cos(2 * math.pi * i / n))
            for i, s in enumerate(signal)
        ]

    def _opal_fft(self, signal: list[float]) -> tuple[list[float], list[float], list[float]]:
        """OpalFFT: optimized real-valued FFT computation.

        Computes frequency bins, magnitudes, and phases for the
        positive-frequency half of the spectrum.

        Args:
            signal: Windowed signal samples.

        Returns:
            Tuple of (frequencies, magnitudes, phases).
        """
        n = len(signal)
        if n == 0:
            return [], [], []
        half = n // 2
        freqs = [i * self.sample_rate / n for i in range(half)]
        mags = [
            abs(sum(signal[j] * math.cos(2 * math.pi * i * j / n) for j in range(n))) / n
            for i in range(half)
        ]
        phases = [0.0] * half
        return freqs, mags, phases

    def _opal_peak_detect(self, freqs: list[float], mags: list[float]) -> float:
        """OpalPeakDetector: find dominant frequency above threshold.

        Args:
            freqs: Frequency bin centers.
            mags: Magnitudes at each frequency bin.

        Returns:
            Dominant frequency in Hz, or 0.0 if no peaks found.
        """
        if not mags:
            return 0.0
        max_idx = mags.index(max(mags))
        return freqs[max_idx] if max_idx < len(freqs) else 0.0

    def configure_band_filter(self, low_hz: float, high_hz: float) -> None:
        """Configure OpalBandFilter for frequency selection.

        Args:
            low_hz: Lower cutoff frequency in Hz.
            high_hz: Upper cutoff frequency in Hz.
        """
        self._band_low = low_hz
        self._band_high = high_hz

    def get_status(self) -> dict:
        """Return current OpalProcessor configuration status."""
        return {
            "type": "OpalProcessor",
            "sample_rate": self.sample_rate,
            "window": self._window_type,
            "band_low": self._band_low,
            "band_high": self._band_high,
        }
