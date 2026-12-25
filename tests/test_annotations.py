"""Annotations are strings here (`from __future__ import annotations`), so nothing
evaluates them unless a test does. A broken annotation would otherwise go unnoticed."""

import inspect
import typing

from rush_analytics import client


def _own_functions():
    for cls in (
        client._Endpoints,
        client.RushAnalyticsClient,
        client.AsyncRushAnalyticsClient,
    ):
        for member in vars(cls).values():
            if inspect.isfunction(member):
                yield member
    yield client._check


def test_every_annotation_in_the_client_can_be_evaluated():
    """Every function defined in the client module has annotations that evaluate."""
    functions = list(_own_functions())
    assert len(functions) > 30
    for function in functions:
        assert typing.get_type_hints(function) is not None, function.__qualname__


def test_the_optional_parameters_are_annotated_as_or_none():
    """The `X | None` annotations keep their `| None`."""
    hints = typing.get_type_hints(client._Endpoints.project_ids)
    assert hints["project_type"] == (int | None)
    delay = typing.get_type_hints(client._Endpoints._delay)
    assert delay["status"] == (int | None)
    assert delay["return"] == (float | None)
