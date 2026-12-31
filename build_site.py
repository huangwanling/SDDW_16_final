"""把網頁檔與共用的 Python 程式複製到 _site/，供 GitHub Pages 部署。"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SHARED_FILES = ["config.py", "ai_client.py", "repository.py", "service.py"]


def build(output: Path = ROOT / "_site") -> Path:
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(ROOT / "web", output, ignore=shutil.ignore_patterns("__pycache__"))
    for name in SHARED_FILES:
        shutil.copy(ROOT / name, output / name)
    return output


if __name__ == "__main__":
    print(f"已建立 {build()}")
