from pathlib import Path
import subprocess, sys

if __name__=="__main__":
    script = Path(__file__).resolve().parents[1]/"Artwork_Layout"/"publish.py"
    subprocess.run([sys.executable,"-B",str(script),*sys.argv[1:],"--figure","Graphical_Abstract"],check=True)
