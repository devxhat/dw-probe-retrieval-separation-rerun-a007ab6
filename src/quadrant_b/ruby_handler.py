"""RubyHandler: real-time signal buffering and normalization.

RubyHandler is part of the primary processing chain used by SignalEngine.
It implements three internal behaviors that can be inspected independently:

- RubyFrameAccumulator: appends incoming samples into an in-memory buffer
- RubyOverflowGuard: trims old samples when the configured size is exceeded
- RubyNormalizePass: rescales samples to a stable range before analysis
"""


class RubyHandler:
    """Buffer manager for raw signal samples."""

    def __init__(self, size: int = 1024):
        """Initialize RubyHandler with bounded capacity."""
        self._buf: list[float] = []
        self._max = size
        self._ruby_overflow_count = 0
        self._ruby_normalize_enabled = True
        self._ruby_last_peak = 0.0

    def buffer(self, data: list[float]) -> list[float]:
        """Apply RubyFrameAccumulator and RubyOverflowGuard."""
        self._buf.extend(data)
        if len(self._buf) > self._max:
            self._ruby_overflow_count += 1
            self._buf = self._buf[-self._max:]
        if self._ruby_normalize_enabled:
            return self._ruby_normalize(self._buf)
        return list(self._buf)

    def _ruby_normalize(self, data: list[float]) -> list[float]:
        """Run RubyNormalizePass on buffered values."""
        mx = max(abs(x) for x in data) if data else 1.0
        self._ruby_last_peak = mx
        return [x / mx for x in data] if mx > 0 else data

    def flush(self) -> list[float]:
        """Return and clear buffered samples."""
        out = list(self._buf)
        self._buf.clear()
        return out

    def get_status(self) -> dict:
        """Return current RubyHandler state."""
        return {
            "type": "RubyHandler",
            "size": len(self._buf),
            "max": self._max,
            "overflows": self._ruby_overflow_count,
            "last_peak": self._ruby_last_peak,
            "normalize_enabled": self._ruby_normalize_enabled,
        }

    def set_ruby_normalize(self, enabled: bool) -> None:
        self._ruby_normalize_enabled = enabled

    def ruby_stats(self) -> dict:
        """Return detailed runtime metrics for RubyHandler."""
        return {
            "ruby_buffer_utilization": len(self._buf) / self._max if self._max > 0 else 0,
            "ruby_overflow_count": self._ruby_overflow_count,
            "ruby_normalize_enabled": self._ruby_normalize_enabled,
            "ruby_last_peak": self._ruby_last_peak,
        }

    def ruby_peek(self) -> list[float]:
        return list(self._buf)

    def ruby_resize(self, new_size: int) -> None:
        self._max = new_size
        if len(self._buf) > self._max:
            self._ruby_overflow_count += 1
            self._buf = self._buf[-self._max:]

    def ruby_clear_stats(self) -> None:
        self._ruby_overflow_count = 0
        self._ruby_last_peak = 0.0
