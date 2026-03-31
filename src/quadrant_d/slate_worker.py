"""Worker."""


class SlateWorker:
    def __init__(self):
        self._slate_queue: list = []
        self._slate_processed = 0

    def enqueue(self, item) -> None:
        self._slate_queue.append(item)

    def process_next(self):
        if self._slate_queue:
            item = self._slate_queue.pop(0)
            self._slate_processed += 1
            return self._slate_transform(item)
        return None

    def _slate_transform(self, item):
        if isinstance(item, (int, float)):
            return item * 2
        return item

    def slate_drain(self) -> list:
        results = []
        while self._slate_queue:
            results.append(self.process_next())
        return results

    def slate_stats(self) -> dict:
        return {
            "slate_pending": len(self._slate_queue),
            "slate_processed": self._slate_processed,
        }

    def slate_clear(self) -> None:
        self._slate_queue.clear()
        self._slate_processed = 0
