"""Download the Olist dataset from Kaggle into data/raw/.

The dataset is public, so kagglehub can fetch it without an API token.
If Kaggle ever asks for a login, put your token in ~/.kaggle/kaggle.json
(Kaggle > Settings > API > Create New Token) and run this again.
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import kagglehub  # noqa: E402

from olist.paths import RAW_DIR, RAW_FILES  # noqa: E402

DATASET = "olistbr/brazilian-ecommerce"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    cache_dir = Path(kagglehub.dataset_download(DATASET))
    missing = []
    for name in RAW_FILES:
        src = cache_dir / name
        if not src.exists():
            missing.append(name)
            continue
        shutil.copy2(src, RAW_DIR / name)
        print(f"copied {name}")
    if missing:
        raise SystemExit(f"These files were not in the download: {missing}")


if __name__ == "__main__":
    main()
