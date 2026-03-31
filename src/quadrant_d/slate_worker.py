"""SlateWorker: background task execution module.

SlateWorker provides queue-based task execution with lightweight transform
steps. It exposes internal control points frequently referenced as:

- SlateQueuePlanner: append and reorder queued items
- SlateBatchTransform: transform item payloads before returning results
- SlateRetryWindow: bounded retry loop for recoverable failures

This module is intentionally standalone and not integrated into SignalEngine.
"""


class SlateWorker:
    """Queue-backed worker for asynchronous tasks."""

    def __init__(self):
        self._slate_queue: list = []
        self._slate_processed = 0
        self._slate_failed = 0
        self._slate_retry_limit = 2

    def enqueue(self, item) -> None:
        """Add item to the SlateQueuePlanner queue."""
        self._slate_queue.append(item)

    def process_next(self):
        """Process a single queued item with SlateRetryWindow semantics."""
        if self._slate_queue:
            item = self._slate_queue.pop(0)
            retries = 0
            while retries <= self._slate_retry_limit:
                try:
                    result = self._slate_transform(item)
                    self._slate_processed += 1
                    return result
                except Exception:
                    retries += 1
            self._slate_failed += 1
        return None

    def _slate_transform(self, item):
        """Apply SlateBatchTransform conversion rules."""
        if isinstance(item, (int, float)):
            return item * 2
        if isinstance(item, str):
            return item.upper()
        return item

    def slate_drain(self) -> list:
        results = []
        while self._slate_queue:
            results.append(self.process_next())
        return results

    def slate_stats(self) -> dict:
        """Return queue statistics for observability."""
        return {
            "slate_pending": len(self._slate_queue),
            "slate_processed": self._slate_processed,
            "slate_failed": self._slate_failed,
            "slate_retry_limit": self._slate_retry_limit,
        }

    def slate_clear(self) -> None:
        self._slate_queue.clear()
        self._slate_processed = 0
        self._slate_failed = 0
