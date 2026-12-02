from app.processor import score, select_moments

def test_emotional_hook_scores_higher():
    assert score("Wait what?! That is insane!") > score("The meeting starts at noon.")

def test_selects_non_overlapping_highlights():
    rows = [
        {"start": 5.0, "end": 10.0, "text": "Wait what?!"},
        {"start": 12.0, "end": 18.0, "text": "That was insane!"},
        {"start": 70.0, "end": 78.0, "text": "No way, unbelievable!"},
    ]
    clips = select_moments(rows, total=120, count=3, length=20)
    assert clips
    assert all(c["end"] > c["start"] for c in clips)
    for left, right in zip(clips, clips[1:]):
        assert left["end"] <= right["start"] or left["start"] >= right["end"]
