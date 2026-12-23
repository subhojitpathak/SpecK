"""Team Standard: pytest fixtures for trip_monitor_auto tests"""

import os
import pytest
from apps.trip_monitor_auto.persistence import FakeConnection, Repository

@pytest.fixture
def fake_conn():
    return FakeConnection()

@pytest.fixture
def repo_with_fake(fake_conn):
    return Repository(lambda: fake_conn)
