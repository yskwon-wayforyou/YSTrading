import os

import pytest

# CI·헤드리스에서 Qt 위젯 테스트 (GUI 시나리오)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture
def anyio_backend():
    return "asyncio"
