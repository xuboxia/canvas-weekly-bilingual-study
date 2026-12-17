#!/usr/bin/env python3
"""Build a reproducible public ZIP from the skill's explicit package paths."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'canvas-weekly-bilingual-study'
ALLOWED = ['LICENSE',
           'README.md',
           'SKILL.md',
           'VERSION',
           'agents/openai.yaml',
           'assets/guide.css',
           'assets/guide.js',
           'examples/demo-slides.txt',
           'examples/demo-transcript.txt',
           'examples/finance/demo-slides.txt',
           'examples/finance/demo-transcript.txt',
           'examples/finance/week-01.html',
           'examples/finance/week-01.json',
           'examples/index.html',
           'examples/week-01.html',
           'examples/week-01.json',
           'references/collection.md',
           'references/getting-started.md',
           'references/html-contract.md',
           'references/weekly-authoring.md',
           'scripts/archive_io.py',
           'scripts/canvas_sync.py',
           'scripts/import_materials.py',
           'scripts/make_release.py',
           'scripts/render_week.py',
           'scripts/study_files.py',
           'tests/test_helpers.py',
           'tests/test_workflows.py']


def build(out):
    version = (ROOT / 'VERSION').read_text().strip()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    dest = out / f'{NAME}-v{version}.zip'
    files = [ROOT / name for name in ALLOWED]
    if any(p.is_symlink() or not p.is_file() or p.resolve() != p for p in files):
        raise ValueError('Package inputs must be ordinary release files')
    with zipfile.ZipFile(dest, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(files):
            info = zipfile.ZipInfo(f'{NAME}/{path.relative_to(ROOT).as_posix()}', date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    (out / f'{dest.name}.sha256').write_text(f'{digest}  {dest.name}\n')
    with zipfile.ZipFile(dest) as archive:
        if archive.testzip(): raise ValueError('ZIP integrity check failed')
    return {'version': version, 'file': dest.name, 'bytes': dest.stat().st_size, 'sha256': digest, 'members': len(files)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--out', required=True)
    print(json.dumps(build(parser.parse_args().out), indent=2))
