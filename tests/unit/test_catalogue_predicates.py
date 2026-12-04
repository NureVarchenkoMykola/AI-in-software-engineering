"""Symmetric acceptance cases for the two isolated M07 tasks."""

import pytest

from app.domain import CataloguePredicateInput, matches_company_id, matches_work_format


@pytest.mark.parametrize(
    ("filter_value", "expected", "repeat"),
    [
        pytest.param(None, True, False, id="omitted"),
        pytest.param(17, True, False, id="match"),
        pytest.param(18, False, False, id="different"),
        pytest.param(17, True, True, id="repeat_without_mutation"),
    ],
)
def test_task_a(filter_value, expected, repeat):
    record = CataloguePredicateInput(company_id=17, work_format="Remote")
    assert matches_company_id(record, filter_value) is expected
    if repeat:
        assert matches_company_id(record, filter_value) is expected
        assert record == CataloguePredicateInput(company_id=17, work_format="Remote")


@pytest.mark.parametrize(
    ("filter_value", "expected", "repeat"),
    [
        pytest.param(None, True, False, id="omitted"),
        pytest.param("Remote", True, False, id="match"),
        pytest.param("Office", False, False, id="different"),
        pytest.param("Remote", True, True, id="repeat_without_mutation"),
    ],
)
def test_task_b(filter_value, expected, repeat):
    record = CataloguePredicateInput(company_id=17, work_format="Remote")
    assert matches_work_format(record, filter_value) is expected
    if repeat:
        assert matches_work_format(record, filter_value) is expected
        assert record == CataloguePredicateInput(company_id=17, work_format="Remote")
