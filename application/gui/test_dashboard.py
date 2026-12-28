"""Server-side interaction test using NiceGUI's simulated user."""
import json

import pytest
from nicegui.testing import User

pytest_plugins = ['nicegui.testing.user_plugin']


@pytest.mark.asyncio
async def test_replay_controls(user: User):
    import dashboard  # register UI after test app initialisation

    await user.open('/')
    await user.should_see('Experiment overview')
    await user.should_see('SIMULATION')
    await user.should_see('Air humidity')
    user.find('Pause').click()
    await user.should_see('Play')
    user.find('Reset').click()
    await user.should_see('Sample 001 / 181')
    user.find('Step').click()
    await user.should_see('Sample 002 / 181')
    expected = dashboard.SAMPLES[1]['environment']['relative_humidity_pct']
    await user.should_see(f'{expected:.2f}')
    user.find('Download JSON').click()
    response = await user.download.next()
    assert response.status_code == 200
    assert json.loads(response.content)['samples'] == dashboard.SAMPLES
