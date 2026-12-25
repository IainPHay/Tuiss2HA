"""Regression tests for the observed TS5001 battery advertisement."""

import pytest

from custom_components.tuiss2ha.protocol import parse_ts5001_battery

ADDRESS = "F0:B2:5F:3C:8C:1D"
PREFIX = bytes.fromhex("f0 b2 5f 3c 8c 1d 11 22 07 02")


@pytest.mark.parametrize(("suffix", "expected"), [("02 01", True), ("01 01", False)])
def test_observed_battery_flags(suffix, expected):
    assert parse_ts5001_battery("TS5001", ADDRESS, {89: PREFIX + bytes.fromhex(suffix)}) is expected


@pytest.mark.parametrize(
    ("name", "address", "data"),
    [
        ("TS5101", ADDRESS, {89: PREFIX + bytes.fromhex("02 01")}),
        (None, ADDRESS, {89: PREFIX + bytes.fromhex("02 01")}),
        ("TS5001", ADDRESS, {}),
        ("TS5001", ADDRESS, {90: PREFIX + bytes.fromhex("02 01")}),
        ("TS5001", ADDRESS, {89: PREFIX}),
        ("TS5001", ADDRESS, {89: PREFIX + bytes.fromhex("02 01 00")}),
        ("TS5001", ADDRESS, {89: PREFIX + bytes.fromhex("03 01")}),
        ("TS5001", ADDRESS, {89: PREFIX + bytes.fromhex("02 00")}),
        ("TS5001", "invalid", {89: PREFIX + bytes.fromhex("02 01")}),
        ("TS5001", "00:00:00:00:00:00", {89: PREFIX + bytes.fromhex("02 01")}),
        ("TS5001", ADDRESS, {89: PREFIX[:6] + bytes.fromhex("12 22 07 02 02 01")}),
    ],
)
def test_unrecognised_packets_are_ignored(name, address, data):
    assert parse_ts5001_battery(name, address, data) is None


def test_passive_updates_only_on_recognised_changes():
    from unittest.mock import MagicMock

    from custom_components.tuiss2ha.hub import TuissBlind

    blind = TuissBlind.__new__(TuissBlind)
    blind.host = ADDRESS
    blind._battery_status = False
    blind._last_battery_check = None
    blind.publish_updates = MagicMock()

    low = {89: PREFIX + bytes.fromhex("02 01")}
    good = {89: PREFIX + bytes.fromhex("01 01")}
    blind.update_advertised_battery("TS5001", low)
    blind.update_advertised_battery("TS5001", low)
    blind.update_advertised_battery("TS5001", {})
    assert blind._battery_status is True
    assert blind.publish_updates.call_count == 1
    blind.update_advertised_battery("TS5001", good)
    assert blind._battery_status is False
    assert blind.publish_updates.call_count == 2
    assert blind._last_battery_check is None
