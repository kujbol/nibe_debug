"""Fixtures for testing NIBE Smart Debugger & Optimizer."""

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Enable custom integrations for Home Assistant tests."""
    yield
