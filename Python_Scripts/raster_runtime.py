"""Use the PROJ database shipped with the rasterio wheel in this process."""
import os
from importlib.util import find_spec
from pathlib import Path

spec = find_spec("rasterio")
if spec is not None and spec.origin:
    data = Path(spec.origin).parent / "proj_data"
    if (data / "proj.db").is_file():
        os.environ["PROJ_DATA"] = str(data)
        os.environ["PROJ_LIB"] = str(data)

import rasterio

