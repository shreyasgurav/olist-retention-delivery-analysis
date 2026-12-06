"""Draw every README chart into docs/images/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from olist.charts import ALL  # noqa: E402

for chart in ALL:
    chart()
    print(f"drew {chart.__name__}")
