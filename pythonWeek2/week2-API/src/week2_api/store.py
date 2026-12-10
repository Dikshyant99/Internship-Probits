from itertools import count

from week2_api.models import Job


class Store:
    """Keeps all the data in memory. Week 3 replaces this with a database."""

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        """Delete everything and restart the ids at 1. Tests call this."""
        self.jobs: dict[int, Job] = {}
        self._job_ids = count(start=1)

    def next_job_id(self) -> int:
        """Give the id for the next new job: 1, then 2, then 3..."""
        return next(self._job_ids)


# The one store the whole app shares
store = Store()