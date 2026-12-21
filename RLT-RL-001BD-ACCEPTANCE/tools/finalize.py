"""Decide, seal, archive and read back, with the finalizer accepted in 001A; only the stage list differs."""
import importlib.util, sys
from pathlib import Path
s = importlib.util.spec_from_file_location("f", Path(__file__).resolve().parents[2] / "RLT-RL-001A/finalize.py"); f = importlib.util.module_from_spec(s); s.loader.exec_module(f)
f.STAGES = "S01-SOURCE S02-QUOTATION S03-LEAN S04-EXPORTS S05-INVENTORY S06-REPORTS S07-FINITE S08-RLT-SOURCE S09-CONTROLS S10-RLT-LIBRARY S11-REPLAY S12-REPLAY-CONTROL".split()
f.SOURCES = ("lean", "rlt", "rlt-target", "rlt-rv", "lean-4.37.0-rc1-linux")
sys.exit(f.main())
