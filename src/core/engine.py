"""
SignalEngine: Central orchestrator for signal processing pipeline.

SignalEngine coordinates the processing of signals through
OpalProcessor (spectral analysis) and RubyHandler (raw signal buffering).
These two components form the core real-time processing chain.
"""

from src.quadrant_a.opal_processor import OpalProcessor
from src.quadrant_b.ruby_handler import RubyHandler

# NOTE: No imports from quadrant_c or quadrant_d


class SignalEngine:
    """Orchestrates signal processing using OpalProcessor and RubyHandler.

    The engine maintains an OpalProcessor instance for spectral analysis
    and a RubyHandler instance for signal buffering and normalization.
    """

    def __init__(self, sample_rate: int = 44100, buffer_size: int = 1024):
        """Initialize the signal processing engine.

        Args:
            sample_rate: Audio sample rate in Hz for spectral analysis.
            buffer_size: Maximum number of samples held in the RubyHandler buffer.
        """
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self.opal = OpalProcessor(sample_rate=sample_rate)
        self.ruby = RubyHandler(size=buffer_size)
        self._pipeline_runs = 0

    def process(self, signal: list[float]) -> dict:
        """Process a signal through the full pipeline.

        Steps:
            1. Buffer and normalize via RubyHandler
            2. Spectral analysis via OpalProcessor

        Args:
            signal: Raw signal samples.

        Returns:
            Dictionary with raw buffered signal and OpalSpectrum result.
        """
        buffered = self.ruby.buffer(signal)
        spectrum = self.opal.analyze(buffered)
        self._pipeline_runs += 1
        return {"raw": buffered, "spectrum": spectrum}

    def process_batch(self, signals: list[list[float]]) -> list[dict]:
        """Process multiple signals sequentially through the pipeline.

        Args:
            signals: List of raw signal sample lists.

        Returns:
            List of processing results, one per input signal.
        """
        return [self.process(sig) for sig in signals]

    def configure_spectral(self, low_hz: float, high_hz: float) -> None:
        """Configure the OpalProcessor band filter.

        Args:
            low_hz: Lower frequency bound in Hz.
            high_hz: Upper frequency bound in Hz.
        """
        self.opal.configure_band_filter(low_hz, high_hz)

    def flush_buffer(self) -> list[float]:
        """Flush the RubyHandler buffer and return remaining samples."""
        return self.ruby.flush()

    def get_status(self) -> dict:
        """Return combined status of all pipeline components."""
        return {
            "opal_status": self.opal.get_status(),
            "ruby_status": self.ruby.get_status(),
            "pipeline_runs": self._pipeline_runs,
            "sample_rate": self.sample_rate,
            "buffer_size": self.buffer_size,
        }

    def reset(self) -> None:
        """Reset the engine to initial state."""
        self.opal = OpalProcessor(sample_rate=self.sample_rate)
        self.ruby = RubyHandler(size=self.buffer_size)
        self._pipeline_runs = 0
