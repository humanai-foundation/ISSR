"""Regression test: the "Average Tone Intensity per Speaker" chart must be
built from the tone_intensity column, not from sentiment_score."""

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest
import seaborn as sns

from src import plotting


@pytest.fixture
def captured_frames(monkeypatch):
    captured = []
    real_barplot = sns.barplot

    def spy(*args, **kwargs):
        data = kwargs.get("data")
        if data is not None and list(data.columns) == ["speaker_id", "intensity"]:
            captured.append(data.copy())
        return real_barplot(*args, **kwargs)

    monkeypatch.setattr(sns, "barplot", spy)
    return captured


def _sample_df():
    return pd.DataFrame(
        {
            "speaker_id": ["SPEAKER_00", "SPEAKER_00", "SPEAKER_01", "SPEAKER_01"],
            "start_time": ["0.0s", "5.0s", "0.0s", "5.0s"],
            "end_time": ["5.0s", "10.0s", "5.0s", "10.0s"],
            "transcribed_content": ["hello world", "more words here", "hi", "bye now"],
            # Deliberately different from tone_intensity so the two cannot be
            # confused: speaker 0 has strong sentiment but a quiet tone, and
            # speaker 1 the reverse.
            "sentiment_score": [-0.9, -0.7, 0.1, 0.1],
            "tone_intensity": [0.05, 0.15, 0.9, 0.7],
        }
    )


def test_tone_intensity_chart_uses_tone_intensity_column(captured_frames):
    plotting.plot_speaker_charts(_sample_df())

    assert len(captured_frames) == 1
    intensity = captured_frames[0].set_index("speaker_id")["intensity"]

    assert intensity["SPEAKER_00"] == pytest.approx(0.10)
    assert intensity["SPEAKER_01"] == pytest.approx(0.80)
