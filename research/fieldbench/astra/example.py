"""Export the illustrative case from Jangany for the vector figure on page two."""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fetch import CACHE, OUT
from instruments import centered, raw
from sensors import hv_curve


def main():
    with zipfile.ZipFile(CACHE / "madagascar.zip") as z:
        [name] = [k for k in z.namelist() if "/2-Raw_HVSR_Data/" in k and k.endswith("/L1_03.SAF")]
        y, hz, _ = raw(z, name)
    f, h = hv_curve(centered(y, 600 * hz), hz)
    assert f[h.argmax()] == 40
    pd.DataFrame({"frequency": f, "hv": np.exp(h)}).to_csv(
        OUT / "astra/example.csv", index=False, float_format="%.9g"
    )


if __name__ == "__main__":
    main()
