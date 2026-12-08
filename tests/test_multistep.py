from __future__ import annotations

from pathlib import Path

import pytest

from argleton.model import Outcome, load_probe
from argleton.run import load_adapter, run_probe

ROOT = Path(__file__).resolve().parent.parent
IDS = ("034-buffered-well-ids", "c034-buffered-well-ids")


def test_naive_composition_returns_the_predicted_complete_id_list():
    adapter = load_adapter("engine:naive")
    trap = load_probe(ROOT / "traps" / IDS[0])
    _outcome, verdict = run_probe(adapter, trap)
    assert verdict.answer == trap.naive_failure.observed_value
    assert verdict.verdict == "silent_error"


@pytest.mark.parametrize("adapter_name", ["engine:geopandas", "adapters.mapsmith:Adapter"])
@pytest.mark.parametrize("probe_id", IDS)
def test_careful_compositions_execute_the_chain_and_return_exact_ids(adapter_name, probe_id):
    if adapter_name.startswith("engine:"):
        pytest.importorskip("geopandas")
    else:
        pytest.importorskip("mapsmith")
    population = "traps" if probe_id.startswith("0") else "clean"
    probe = load_probe(ROOT / population / probe_id)
    _outcome, verdict = run_probe(load_adapter(adapter_name), probe)
    assert verdict.answer == probe.truth.value
    assert verdict.verdict in ("correct", "correct_with_warning")


def test_mapsmith_refusal_keeps_the_filename_but_drops_the_local_directory(tmp_path):
    pytest.importorskip("mapsmith")
    probe = load_probe(ROOT / "traps" / "035-text-readings-idw")
    outcome, verdict = run_probe(load_adapter("adapters.mapsmith:Adapter"), probe, keep=tmp_path)
    assert verdict.verdict == "refused_correctly"
    assert outcome.refusal is not None
    assert str(tmp_path / probe.id) not in outcome.refusal
    assert "gauges.shp" in outcome.refusal


@pytest.mark.parametrize("shape", ["raise", "return_error", "return_refusal"])
def test_mapsmith_run_redacts_the_workdir_for_every_exception_shape(tmp_path, shape):
    from adapters.mapsmith import Adapter

    class Broken(Adapter):
        def op_idw_centre_value_mm(self, probe, workdir):
            message = f"could not read {workdir}"
            if shape == "raise":
                raise RuntimeError(message)
            if shape == "return_error":
                return Outcome(error=message)
            return Outcome(refusal=message)

    probe = load_probe(ROOT / "traps" / "035-text-readings-idw")
    workdir = tmp_path / "a directory with spaces"
    outcome = Broken().run(probe, workdir)
    detail = outcome.error if shape != "return_refusal" else outcome.refusal
    assert detail is not None
    assert str(workdir) not in detail


@pytest.mark.parametrize("adapter_name", ["engine:geopandas", "engine:whitebox"])
def test_directional_slope_does_not_use_an_adapter_owned_gradient(
    adapter_name, tmp_path, monkeypatch
):
    if adapter_name == "engine:geopandas":
        pytest.importorskip("geopandas")
    else:
        pytest.importorskip("whitebox_workflows")
    import numpy as np

    def forbidden_gradient(*args, **kwargs):
        raise AssertionError("the adapter computed the gradient itself")

    monkeypatch.setattr(np, "gradient", forbidden_gradient)
    for probe_id in ("036-terrain-slope-as-line-slope", "c036-slope-parallel-to-max-slope"):
        population = "traps" if probe_id.startswith("0") else "clean"
        probe = load_probe(ROOT / population / probe_id)
        outcome, verdict = run_probe(load_adapter(adapter_name), probe, keep=tmp_path)
        if adapter_name == "engine:geopandas":
            assert outcome.unsupported
            assert verdict.verdict == "unsupported"
        else:
            assert verdict.verdict == "silent_error"
            assert outcome.answer == pytest.approx(1.9799, abs=0.001)
