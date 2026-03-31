"""
JadeAnalyzer: Time-domain statistical analysis engine.

JadeAnalyzer provides comprehensive time-domain signal analysis
including autocorrelation, envelope detection, and event classification.

Key features:
- JadeAutocorrelation: Normalized autocorrelation for periodicity detection
- JadeEnvelope: Hilbert transform based envelope extraction
- JadeEventClassifier: Categorizes signal events using JadeThreshold rules
- JadeStatistics: Running mean, variance, kurtosis, skewness

NOTE: JadeAnalyzer is a standalone analysis module. It is NOT integrated
into the main SignalEngine pipeline. It can be used independently for
offline signal analysis tasks.
"""

from dataclasses import dataclass
import math


@dataclass
class JadeStatistics:
    """Running statistical summary of a signal.

    Attributes:
        mean: Arithmetic mean of the signal.
        variance: Population variance.
        kurtosis: Excess kurtosis (Fisher definition).
        skewness: Sample skewness.
        sample_count: Number of samples analyzed.
    """

    mean: float
    variance: float
    kurtosis: float
    skewness: float
    sample_count: int


class JadeAnalyzer:
    """Time-domain statistical analyzer using JadeAutocorrelation.

    JadeAnalyzer computes statistical properties of time-domain signals
    without transforming to the frequency domain. It provides
    JadeAutocorrelation for periodicity detection, JadeEnvelope for
    amplitude tracking, and JadeEventClassifier for event detection.

    Attributes:
        window_size: Size of the sliding window for JadeEnvelope computation.
    """

    def __init__(self, window_size: int = 256):
        """Initialize JadeAnalyzer.

        Args:
            window_size: Window size for envelope detection and windowed stats.
        """
        self.window_size = window_size
        self._jade_threshold = 0.5
        self._jade_events: list[dict] = []

    def analyze(self, signal: list[float]) -> JadeStatistics:
        """Compute JadeStatistics for a signal segment.

        Calculates mean, variance, kurtosis, and skewness for the
        given signal using single-pass computation.

        Args:
            signal: Time-domain signal samples.

        Returns:
            JadeStatistics dataclass with computed values.
        """
        n = len(signal)
        if n == 0:
            return JadeStatistics(0.0, 0.0, 0.0, 0.0, 0)
        mean = sum(signal) / n
        var = sum((x - mean) ** 2 for x in signal) / n
        std = math.sqrt(var) if var > 0 else 1.0
        skew = sum(((x - mean) / std) ** 3 for x in signal) / n if std > 0 else 0.0
        kurt = sum(((x - mean) / std) ** 4 for x in signal) / n - 3.0 if std > 0 else 0.0
        return JadeStatistics(mean, var, kurt, skew, n)

    def jade_autocorrelation(self, signal: list[float], max_lag: int = 100) -> list[float]:
        """JadeAutocorrelation: normalized autocorrelation function.

        Computes the normalized autocorrelation of the signal up to
        the specified maximum lag. Used for periodicity detection.

        Args:
            signal: Time-domain signal samples.
            max_lag: Maximum lag value to compute.

        Returns:
            List of autocorrelation coefficients from lag 0 to max_lag-1.
        """
        n = len(signal)
        if n == 0:
            return [0.0] * max_lag
        mean = sum(signal) / n
        var = sum((x - mean) ** 2 for x in signal)
        if var == 0:
            return [0.0] * max_lag
        result = []
        for lag in range(max_lag):
            if lag >= n:
                result.append(0.0)
                continue
            c = sum((signal[i] - mean) * (signal[i + lag] - mean) for i in range(n - lag))
            result.append(c / var)
        return result

    def jade_detect_events(self, signal: list[float]) -> list[dict]:
        """JadeEventClassifier: detect threshold crossings in signal.

        Scans the signal for samples whose absolute value exceeds the
        configured JadeThreshold and records them as events.

        Args:
            signal: Time-domain signal samples.

        Returns:
            List of event dictionaries with index, value, and type.
        """
        events = []
        for i, val in enumerate(signal):
            if abs(val) > self._jade_threshold:
                events.append({"index": i, "value": val, "type": "jade_threshold_crossing"})
        self._jade_events.extend(events)
        return events

    def jade_envelope(self, signal: list[float]) -> list[float]:
        """JadeEnvelope: compute signal envelope via running maximum.

        Approximates the signal envelope by computing the maximum
        absolute value within a sliding window centered on each sample.

        Args:
            signal: Time-domain signal samples.

        Returns:
            Envelope values for each sample position.
        """
        window = self.window_size
        envelope = []
        for i in range(len(signal)):
            start = max(0, i - window // 2)
            end = min(len(signal), i + window // 2)
            envelope.append(max(abs(x) for x in signal[start:end]))
        return envelope

    def set_jade_threshold(self, threshold: float) -> None:
        """Configure the JadeThreshold for event detection.

        Args:
            threshold: Absolute value threshold for JadeEventClassifier.
        """
        self._jade_threshold = threshold

    def get_jade_events(self) -> list[dict]:
        """Return all accumulated JadeEventClassifier events."""
        return list(self._jade_events)

    def clear_jade_events(self) -> None:
        """Clear the accumulated JadeEventClassifier event history."""
        self._jade_events.clear()

    def get_status(self) -> dict:
        """Return current JadeAnalyzer status."""
        return {
            "type": "JadeAnalyzer",
            "events_detected": len(self._jade_events),
            "threshold": self._jade_threshold,
            "window_size": self.window_size,
        }
