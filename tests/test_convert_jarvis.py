"""Tests the JARVIS index converter on a SYNTHETIC sample (not real JARVIS data)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import convert_jarvis as c
sample = [
 dict(jid="TEST-1", formula="SiO2", spg_symbol="P3_121", max_ir_mode="1180.5", min_ir_mode="128.2"),
 dict(jid="TEST-2", formula="NaCl", spg_symbol="Fm-3m", max_ir_mode="na", min_ir_mode="na"),   # no IR data: skipped
 dict(jid="TEST-3", formula="In2O3", spg_symbol="Ia-3", max_ir_mode=600.0, min_ir_mode=None),
 dict(jid="TEST-1", formula="SiO2", max_ir_mode=1.0, min_ir_mode=1.0),                          # duplicate jid: skipped
]
out = c.convert(sample)
assert [m["jid"] for m in out] == ["TEST-1", "TEST-3"], out
assert out[0]["elements"] == ["O", "Si"] and out[0]["max_ir_mode"] == 1180.5
assert out[1]["min_ir_mode"] is None
print("convert_jarvis: ok")
