import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from followup.service import Tracker  # noqa: E402
from followup.storage import Storage  # noqa: E402

TODAY = date(2027, 1, 10)


@pytest.fixture
def tracker():
    storage = Storage(":memory:")
    yield Tracker(storage, today_fn=lambda: TODAY)
    storage.close()
