"""Role 3: malformed model output and evidence-box boundary regressions."""
import pytest
from PIL import Image

from lab25.geometry import box_errors
from lab25.overlay import draw_overlay
from lab25.pipeline import enforce_consistency


@pytest.mark.parametrize("box", [
    None, [], "1234", [True, 0, 500, 500],
    [0, 0, float("nan"), 500], [0, 0, float("inf"), 500],
    [0, 0, 40, 50],  # Exactly the excluded lower area bound.
    [0, 0, 1000, 900],  # Exactly the excluded upper area bound.
])
def test_invalid_boxes_become_safe_abstentions(box):
    assert box_errors(box)
    out = enforce_consistency({"decision": "APPROVE", "abstain": False}, box)
    assert out["decision"] == "ABSTAIN"
    assert out["abstain"] is True
    assert out["abstain_reason"] == "MISSING_EVIDENCE"
    assert out["box_norm1000"] is None
    assert out["consistency_fix"]


def test_rounding_cannot_produce_invalid_output_box():
    box = [0, 0, 40.4, 50]
    assert box_errors(box) == []
    out = enforce_consistency({"decision": "APPROVE"}, box)
    assert out["decision"] == "ABSTAIN"
    assert out["box_norm1000"] is None
    assert out["consistency_fix"]


@pytest.mark.parametrize("fields", [None, [], "APPROVE", {}, {"decision": 12}])
def test_malformed_fields_do_not_crash(fields):
    out = enforce_consistency(fields, [100, 100, 500, 500])
    assert out["decision"] == "ABSTAIN"
    assert out["box_norm1000"] is None


def test_explicit_abstention_overrides_approve_and_preserves_reason():
    fields = {"decision": "APPROVE", "abstain": True,
              "abstain_reason": "occlusion", "rationale": "Signature covered"}
    out = enforce_consistency(fields, [100, 100, 500, 500])
    assert out["decision"] == "ABSTAIN"
    assert out["abstain_reason"] == "OCCLUDED"
    assert out["box_norm1000"] is None
    assert out["rationale"] == fields["rationale"]
    assert fields["decision"] == "APPROVE"  # Do not mutate the parsed response.


def test_reject_clears_stale_abstention_reason():
    out = enforce_consistency(
        {"decision": "reject", "abstain": False, "abstain_reason": "BLURRY"},
        [100, 100, 500, 500],
    )
    assert out["decision"] == "REJECT" and out["abstain"] is False
    assert out["abstain_reason"] is None
    assert out["box_norm1000"] == [100, 100, 500, 500]
    assert out["consistency_fix"]


def test_clean_abstention_needs_no_fix():
    out = enforce_consistency(
        {"decision": "ABSTAIN", "abstain": True, "abstain_reason": "BLURRY"}, None,
    )
    assert out["consistency_fix"] is None


def test_overlay_handles_abstention_without_changing_source(tmp_path):
    src = tmp_path / "source.png"
    Image.new("RGBA", (400, 300), "white").save(src)
    original = src.read_bytes()
    out = draw_overlay(src, None, None, tmp_path / "nested" / "overlay.png")
    with Image.open(out) as result:
        assert result.format == "PNG" and result.mode == "RGB"
        assert result.size == (400, 300)
        assert result.getpixel((200, 150)) == (255, 255, 255)
    assert src.read_bytes() == original
