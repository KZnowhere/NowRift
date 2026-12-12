"""Build original assets in isolation. No runtime dependencies on Pillow."""

from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art/v2"))
from studio import finish

PASSES = [
    "character-art",
    "generate-assets",
    "generate-worlds",
    "generate-haven",
    "generate-items",
    "character-layers",
    "enrich-environment",
    "generate-effects",
    "generate-weapon-evolution",
    "generate-outfitters",
    "generate-haven-city",
    "generate-regions",
]


def base(stage):
    scripts = stage / "scripts"
    scripts.mkdir()
    for name in PASSES + ["world-art", "production_art"]:
        shutil.copy(ROOT / "scripts" / (name + ".py"), scripts)
    layout = Path("src/game/world/city-layout.json")
    (stage / layout).parent.mkdir(parents=True)
    shutil.copy(ROOT / layout, stage / layout)
    for name in PASSES:
        subprocess.run(
            [sys.executable, scripts / (name + ".py")], cwd=stage, check=True
        )


def publish(stage, check):
    files = sorted(
        f.relative_to(stage)
        for name in ["public/assets", "art"]
        for f in (stage / name).rglob("*")
        if f.suffix in [".json", ".svg", ".png"]
    )
    changed = [
        p
        for p in files
        if not (ROOT / p).exists()
        or (ROOT / p).read_bytes() != (stage / p).read_bytes()
    ]
    if check and changed:
        raise SystemExit("Stale production art:\n" + "\n".join(map(str, changed)))
    for path in changed:
        (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
        (stage / path).replace(ROOT / path)
    print(f"Checked {len(files)} gameplay artifacts, published {len(changed)} changes.")


if __name__ == "__main__":
    cli = ArgumentParser()
    cli.add_argument("--check", action="store_true")
    cli.add_argument(
        "--preview", action="store_true", help="Build only under work/preview."
    )
    args = cli.parse_args()
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work) as temp:
        stage = Path(temp)
        base(stage)
        finish(stage)
        if args.preview:
            for name in ["public", "art"]:
                shutil.copytree(
                    stage / name, work / "preview" / name, dirs_exist_ok=True
                )
        else:
            publish(stage, args.check)
