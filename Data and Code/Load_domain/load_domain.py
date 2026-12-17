"""Assess the spatial layouts over bending excursions and weighted spectra."""
import argparse
import os
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

from histories import (LAYOUTS, bolt_sections, bolt_series, load_axes, parameters,
                       spectrum, weld_series, weld_tensors)
from fatigue import evaluate_group


def analyse(root):
    spec = spectrum(root)
    params = parameters(root)
    axes = load_axes(root)
    sections = bolt_sections(root)
    peaks, fibres = [], []
    cells = {(layout, branch): {} for layout in LAYOUTS for branch in ("descending", "ascending")}
    for layout in LAYOUTS:
        for group in ("main", "side"):
            evaluate_group(layout, group, axes[layout], bolt_series(sections, params, layout, group),
                           params, spec, peaks, cells, fibres)
        tensors = weld_tensors(root, layout)
        for method in ("DNV", "IIW"):
            evaluate_group(layout, "weld", axes[layout], weld_series(tensors, params, method),
                           params, spec, peaks, cells, fibres)
        del tensors
    return spec, peaks, cells, fibres


def main():
    from tables import export
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=here.parent, help="Data and Code directory")
    parser.add_argument("--output", type=Path, required=True, help="New directory for CSV tables")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    root = args.data_root.resolve(strict=True)
    export(root, args.output, *analyse(root))


if __name__ == "__main__":
    main()
