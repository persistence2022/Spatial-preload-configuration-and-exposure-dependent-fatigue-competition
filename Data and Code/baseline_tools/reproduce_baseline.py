"""Copy validated numerical assets and run MATLAB in an isolated output directory.

The original Research_Assets, publication figures and manuscript files remain
read-only. MATLAB R2024b and a Python environment with PyMuPDF are required.
"""
from pathlib import Path
import argparse
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time

from verify_baseline import verify

HERE = Path(__file__).resolve().parent


def memory_gate():
    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in
            ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")]
    m = Memory()
    m.length = ctypes.sizeof(m)
    assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    used = m.total - m.available
    assert used / m.total <= 0.85, "Physical memory occupancy exceeds 85 percent"
    return {"total_bytes": m.total, "used_bytes": used, "used_fraction": used / m.total}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root", type=Path, required=True)
    p.add_argument("--work-dir", type=Path, required=True)
    p.add_argument("--matlab", type=Path)
    p.add_argument("--figure-python", type=Path)
    p.add_argument("--prepare-only", action="store_true")
    args = p.parse_args()
    src, dst = args.source_root.resolve(), args.work_dir.resolve()
    assert src != dst and not src.is_relative_to(dst), "Use a separate reproduction directory"
    assert not dst.exists(), "Choose a new output directory to preserve earlier runs"
    manifest = json.loads((HERE / "numerical_assets_manifest.json").read_text("utf-8"))
    before = verify(src, manifest, "source")
    gate = memory_gate()
    dst.mkdir(parents=True)
    for item in manifest["files"]:
        target = dst / item["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / item["path"], target)
    verify(dst, manifest, "source")
    receipt = {"passed": True, "physical_memory_gate": gate, "copied_files": len(manifest["files"]),
               "new_FE_jobs": 0, "mode": "prepare" if args.prepare_only else "all"}
    if not args.prepare_only:
        assert args.matlab and args.matlab.is_file(), "Supply the MATLAB R2024b executable"
        assert args.figure_python and args.figure_python.is_file(), "Supply a Python interpreter with PyMuPDF"
        subprocess.run([str(args.figure_python), "-c", "import fitz"], check=True)
        env = os.environ.copy()
        env["FIGURE_PYTHON"] = str(args.figure_python.resolve())
        matlab_path = dst.as_posix().replace("'", "''")
        batch = "cd('" + matlab_path + "');r=run_project('all');assert(r.passed && r.new_FE_jobs==0);"
        start = time.perf_counter()
        subprocess.run([str(args.matlab), "-batch", batch, "-logfile", str(dst / "MATLAB_execution.log")],
                       cwd=dst, env=env, check=True)
        for module, script in [
            ("02_分析代码与数据", "verify_independently.py"),
            ("02_分析代码与数据", "verify_review_independently.py"),
            ("03_来源与材料点包络", "crosscheck_system_implementations.py"),
            ("13_谱暴露与损伤集中", "verify_concentration_independent.py")]:
            subprocess.run([sys.executable, "-X", "utf8", str(dst / module / script)], cwd=dst, check=True)
        cycles = dst / "Reproduced_Cycles"
        subprocess.run([sys.executable, "-X", "utf8", str(dst / "14_循环激活机制/extract_spatial_cycle_activation.py"),
                        "--output-dir", str(cycles)], cwd=dst, check=True)
        receipt["reproduction_verification"] = verify(dst, manifest, "results", cycles)
        receipt["elapsed_seconds"] = time.perf_counter() - start
    after = verify(src, manifest, "source")
    assert before["checked_files"] == after["checked_files"]
    receipt["source_files_unchanged"] = len(after["checked_files"])
    (dst / "baseline_verification.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in receipt.items() if k != "reproduction_verification"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
