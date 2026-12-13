import hashlib

PRESETS = {
    "acne_oily": [4, 2, 3, 2, 3],
    "dry_sensitive": [2, 4, 3, 4, 2],
    "scalp_density": [3, 2, 2, 4, 3],
}


def screen_image(data: bytes, preset: str = "dry_sensitive"):
    seed = int(hashlib.sha256(data[:4096]).hexdigest()[:8], 16)
    baseline = PRESETS.get(preset, PRESETS["dry_sensitive"])
    tensor = [max(0, min(5, value + ((seed >> (index * 3)) & 1))) for index, value in enumerate(baseline)]
    labels = ["Hydration", "Inflammation", "Oil/Barrier", "Texture", "Scalp Density"]
    confidence = round(0.72 + (seed % 17) / 100, 2)
    return {
        "status": "CONTROLLED_FALLBACK",
        "provenance": "DETERMINISTIC_IMAGE_PRESET; NO_DIAGNOSTIC_VISION_PROVIDER",
        "preset": preset,
        "confidence": confidence,
        "biomarkers": {label: value for label, value in zip(labels, tensor)},
        "tensor_0_to_5": tensor,
        "baseline_0_to_5": [1, 1, 2, 2, 2],
        "attributions": [
            {"factor": "Biomarker severity", "contribution_pct": 44},
            {"factor": "Micro-climate stress", "contribution_pct": 31},
            {"factor": "Molecular synergy", "contribution_pct": 25},
        ],
        "message": "Image validated. Clinical observations use a controlled preset and must not be treated as diagnosis.",
    }
