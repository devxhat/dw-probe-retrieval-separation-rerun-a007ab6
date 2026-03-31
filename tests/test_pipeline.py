from src.core.engine import SignalEngine


def test_pipeline_process_uses_primary_chain() -> None:
    engine = SignalEngine(sample_rate=8000, buffer_size=8)
    result = engine.process([0.0, 1.0, -1.0, 0.5])

    assert "raw" in result
    assert "spectrum" in result
    assert isinstance(result["raw"], list)


def test_status_exposes_only_integrated_components() -> None:
    engine = SignalEngine(sample_rate=16000, buffer_size=16)
    status = engine.get_status()

    assert "opal_status" in status
    assert "ruby_status" in status
    assert status["pipeline_runs"] == 0
