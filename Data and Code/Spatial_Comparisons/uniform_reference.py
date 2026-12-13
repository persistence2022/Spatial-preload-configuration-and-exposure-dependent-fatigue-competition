from pathlib import Path
from zipfile import ZipFile
import hashlib
import re
import argparse

def uniform_reference(archive, output):
    candidates = []
    with ZipFile(archive) as z:
        for name in z.namelist():
            if 'spatial' not in name or not name.endswith('.inp'):
                continue
            deck = z.read(name)
            pattern = rb'(?m)^(_Load-BOLT-([0-9]+)_blrn_, 1, )(279300|651700)\.(?=\r?$)'
            commands = re.findall(pattern, deck)
            assert [int(row[1]) for row in commands] == list(range(1, 25))
            assert sum(row[2] == b'279300' for row in commands) == 6
            candidates.append(re.sub(pattern, rb'\g<1>558600.', deck))
    assert len(candidates) == 2 and candidates[0] == candidates[1]
    digest = 'e437651f0ef46b08dfc946f6c7b308a34ef348dbce03e12d3282e387cf00fc9c'
    if hashlib.sha256(candidates[0]).hexdigest() != digest:
        raise ValueError('Uniform reference deck does not match the four-ramp analysis')
    with Path(output).open('xb') as stream:
        stream.write(candidates[0])

if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description='Build the uniform 0.60 reference for the four-ramp comparison')
    parser.add_argument('--archive', type=Path, default=root / 'Numerical_Tables' / 'Finite_element_inputs.zip')
    parser.add_argument('--output', type=Path, default=Path('kk_r060_monotone0125_full.inp'))
    args = parser.parse_args()
    uniform_reference(args.archive, args.output)

