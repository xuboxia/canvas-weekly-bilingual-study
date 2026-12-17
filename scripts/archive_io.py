"""Shared, local-only storage for the Canvas downloader and the upload importer."""
import json
import os
import shutil
import tempfile
from pathlib import Path

from study_files import sha256

CATEGORIES = ('Transcripts', 'Slides', 'Tutorials', 'Final Exam')


def inside(root, rel):
    """Resolve a relative archive path without following existing symbolic links."""
    base, rel = Path(root), Path(rel)
    if base.is_symlink() or rel.is_absolute() or '..' in rel.parts or not rel.parts:
        raise ValueError('Expected an archive-relative path')
    current = base
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('Archive paths cannot contain a symbolic link')
    return current


def prepare(course):
    for sub in (*CATEGORIES, '_Archive/metadata', '_Archive/Original Exports'):
        inside(course, sub).mkdir(mode=0o700, parents=True, exist_ok=True)
    return inside(course, '_Archive/metadata')


def save_json(path, data):
    """Publish the complete next checkpoint or leave the last one untouched."""
    if path.is_symlink():
        raise ValueError('Refusing a linked metadata path')
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as fp:
        try:
            json.dump(data, fp, ensure_ascii=False, indent=2)
            fp.write('\n')
            fp.close()
            os.replace(fp.name, path)
        finally:
            Path(fp.name).unlink(missing_ok=True)


def store_file(source, course, sub, filename, digest):
    """Preserve edited copies, even when a download is identical to an earlier version."""
    directory = inside(course, sub)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not source.is_file() or source.is_symlink() or not source.stat().st_size:
        raise ValueError('Missing or empty file')
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as tmp:
        temp = Path(tmp.name)
        try:
            with source.open('rb') as f:
                shutil.copyfileobj(f, tmp)
            tmp.close()
            if sha256(temp) != digest:
                raise ValueError('Source changed during copy')
            for n in range(1000):
                candidate = inside(directory, filename if not n else f'restored-{n}-{filename}')
                try:
                    os.link(temp, candidate)
                except FileExistsError:
                    if candidate.is_file() and sha256(candidate) == digest:
                        return candidate
                    continue
                except OSError:
                    # exFAT and some shared folders do not support hard links.
                    try:
                        out = candidate.open('xb')
                    except FileExistsError:
                        continue
                    try:
                        with out, temp.open('rb') as f:
                            shutil.copyfileobj(f, out)
                        if sha256(candidate) != digest:
                            raise ValueError('Copy check failed')
                    except BaseException:
                        candidate.unlink(missing_ok=True)
                        raise
                return candidate
            raise ValueError('Too many conflicting copies')
        finally:
            temp.unlink(missing_ok=True)


def verify(course, filename='manifest.json'):
    """Report damage without visiting Canvas or printing local paths."""
    course = Path(course)
    data = json.loads(inside(course, '_Archive/metadata/' + filename).read_text(encoding='utf-8'))
    totals = dict(verified=0, changed=0, missing=0, skipped=0, unresolved=len(data.get('gaps', [])))
    for item in data['resources']:
        if item.get('status') == 'out_of_scope':
            totals['skipped'] += 1
        elif item.get('status') != 'verified':
            totals['unresolved'] += 1
        else:
            path = inside(course, item['path'])
            if not path.is_file():
                totals['missing'] += 1
            elif path.stat().st_size != item['bytes'] or sha256(path) != item['sha256']:
                totals['changed'] += 1
            else:
                totals['verified'] += 1
    totals['status'] = 'partial' if (not totals['verified'] or any(totals[k] for k in
        ('missing', 'changed', 'unresolved'))) else 'files_verified'
    return totals
