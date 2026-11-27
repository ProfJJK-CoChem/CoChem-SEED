import math
import pytest

from app.api_sdbs import fetch_nist, fetch_sdbs
from app.physics_local import generate_3d, predict_ir
from app.socratic_llm import grade_intent


def test_predict_ir_ethanol() -> None:
    res = predict_ir("CCO")
    assert res["status"] == "success"
    assert "Alcohol/Phenol O-H stretch" in res["functional_groups"]
    assert 3400.0 in res["frequencies"]


def test_predict_ir_acetone() -> None:
    res = predict_ir("CC(=O)C")
    assert res["status"] == "success"
    assert "Carbonyl C=O stretch" in res["functional_groups"]
    assert 1715.0 in res["frequencies"]


def test_predict_ir_invalid() -> None:
    res = predict_ir("INVALID_SMILES_STRING")
    assert res["status"] == "invalid_smiles"
    assert res["frequencies"] == []

    with pytest.raises(ValueError, match="Invalid SMILES"):
        predict_ir("")


def test_generate_3d_methane() -> None:
    res = generate_3d("C")
    assert res["status"] == "success"
    assert res["engine"] in {"RDKit-MMFF94", "RDKit-UFF"}
    assert "xyz" in res
    lines = [ln.strip() for ln in res["xyz"].strip().splitlines() if ln.strip()]
    assert lines[0] == "5"
    coords = []
    for ln in lines[1:]:
        parts = ln.split()
        coords.append((parts[0], float(parts[1]), float(parts[2]), float(parts[3])))
    assert len(coords) == 5
    cx, cy, cz = coords[0][1:]
    for elem, x, y, z in coords[1:]:
        assert elem == "H"
        dist = math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2)
        assert 1.00 <= dist <= 1.18


def test_generate_3d_invalid() -> None:
    res = generate_3d("XYZ_NOT_REAL")
    assert res["status"] == "invalid_smiles"
    assert res["xyz"] == ""

    with pytest.raises(ValueError, match="Invalid SMILES"):
        generate_3d("")


def test_fetch_sdbs_and_nist_missing_config() -> None:
    with pytest.raises(NotImplementedError) as excinfo:
        fetch_sdbs("LFQSCWFLJHTTHZ-UHFFFAOYSA-N")
    assert "[MISSING DATA]" in str(excinfo.value)

    with pytest.raises(NotImplementedError) as nist_exc:
        fetch_nist("LFQSCWFLJHTTHZ-UHFFFAOYSA-N")
    assert "[MISSING DATA]" in str(nist_exc.value)

    with pytest.raises(ValueError):
        fetch_sdbs("")


def test_grade_intent() -> None:
    res = grade_intent(
        "student_1",
        "I observe a strong carbonyl peak due to anharmonicity and solvent interaction.",
        1715.0,
        1720.0,
    )
    assert "feedback" in res
    assert res["score"] == 25
    assert len(res["concepts_identified"]) == 2

    with pytest.raises(ValueError, match="student_id"):
        grade_intent("", "anharmonicity", 1715.0, 1720.0)
    with pytest.raises(ValueError, match="positive"):
        grade_intent("student_1", "anharmonicity", -10.0, 1720.0)
