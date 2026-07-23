import pytest

from interogen.evaluation import expected_calibration_error, selective_risk_curve, span_f1


def test_span_f1_uses_character_overlap() -> None:
    metrics = span_f1([(2, 6)], [(4, 8)])

    assert metrics.precision == 0.5
    assert metrics.recall == 0.5
    assert metrics.f1 == 0.5


def test_calibration_and_selective_risk() -> None:
    error = expected_calibration_error([0.9, 0.8, 0.2, 0.1], [True, True, False, False], bins=2)
    curve = selective_risk_curve([0.9, 0.7, 0.4], [0.0, 0.2, 1.0], [0.0, 0.5, 0.8])

    assert error == pytest.approx(0.15)
    assert curve[1].coverage == pytest.approx(2 / 3)
    assert curve[1].risk == pytest.approx(0.1)
