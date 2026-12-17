#!/usr/bin/env python3
"""Organise only the course files the learner selected. No login or network access."""
import argparse
import json
import tempfile
from pathlib import Path

from archive_io import CATEGORIES, inside, prepare, save_json, store_file, verify
from study_files import classify, extract_zip, is_midterm, safe_name, sha256


def ingest(inputs, course, out, include_mst=False, include_video=False):
    root = inside(Path(out).expanduser().absolute(), safe_name(course))
    sources = [Path(p).expanduser().absolute() for p in inputs]
    for src in sources:
        if src.is_symlink() or not src.exists():
            raise ValueError('Select ordinary local files, folders, or a Canvas export')
        if root.resolve().is_relative_to(src.resolve()) or src.resolve().is_relative_to(root.resolve()):
            raise ValueError('Keep the output separate from the input')
    meta = prepare(root)
    manifest = inside(meta, 'uploads.json')
    old = json.loads(manifest.read_text(encoding='utf-8')) if manifest.exists() else {}
    if old and old.get('course') != course:
        raise ValueError('Choose a different output folder for this course')
    report = dict(course=course, mode='selected_files', resources=old.get('resources', []),
                  gaps=[], skipped=0, archive_count=0)
    by_key = {(r['sha256'], r['role'], r['original_name']): r for r in report['resources']}

    def collect(src, relative):
        if src.is_symlink() or any(p.startswith('.') or p in {'__MACOSX', '__pycache__'}
                                   for p in relative.parts):
            report['skipped'] += 1
            return
        if not src.is_file():
            return
        if src.name.lower() in ('credentials.json', 'cookies.txt', 'cookies.json', 'token.json',
                               'id_rsa', 'id_ed25519') or src.suffix.lower() in {'.pem','.p12','.key'}:
            report['skipped'] += 1
            return
        if ((not include_mst and is_midterm(relative)) or
                (not include_video and src.suffix.lower() in {'.mp4','.mov','.mkv','.webm','.avi','.m4v'})):
            report['skipped'] += 1
            return
        name = safe_name(src.name)
        if not src.stat().st_size:
            report['gaps'].append(dict(name=name, reason='empty_file'))
            return
        role = classify(relative)
        digest = sha256(src)
        target = store_file(src, root, role, digest[:12] + '-' + name, digest)
        row = dict(path=target.relative_to(root).as_posix(), original_name=name, role=role,
                   bytes=target.stat().st_size, sha256=digest, status='verified',
                   mapping_status='unreviewed', week=None)
        key = (digest, role, name)
        if key in by_key:
            by_key[key]['path'] = row['path']
        else:
            by_key[key] = row
            report['resources'].append(row)

    for src in sources:
        if src.is_dir():
            for f in sorted(src.rglob('*')):
                collect(f, f.relative_to(src))
        elif src.suffix.lower() in ('.zip','.imscc'):
            with tempfile.TemporaryDirectory() as tmp:
                info = extract_zip(src, tmp)
                report['archive_count'] += 1
                report['skipped'] += len(info['skipped'])
                for f in sorted(Path(tmp).rglob('*')):
                    collect(f, f.relative_to(tmp))
        else:
            collect(src, Path(src.name))
    save_json(manifest, report)
    result = verify(root, 'uploads.json')
    result.update(skipped=report['skipped'], scope='selected_files_only',
                  by_folder={cat:sum(r['role'] == cat for r in report['resources'])
                             for cat in (*CATEGORIES, '_Archive/Needs Review', '_Archive/Other')})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    add = sub.add_parser('import')
    add.add_argument('sources', nargs='+')
    add.add_argument('--course', required=True)
    add.add_argument('--out', default='Study Archive')
    add.add_argument('--include-mst', action='store_true')
    add.add_argument('--include-video', action='store_true')
    check = sub.add_parser('verify')
    check.add_argument('course_directory')
    check.add_argument('--source', choices=['uploads','canvas'], default='uploads')
    args = parser.parse_args()
    try:
        if args.command == 'import':
            result = ingest(args.sources, args.course, args.out, args.include_mst, args.include_video)
        else:
            result = verify(args.course_directory, 'uploads.json' if args.source == 'uploads' else 'manifest.json')
    except (ValueError, OSError, KeyError) as e:
        parser.error('Could not process the selected material (' + type(e).__name__ + '). Check the inputs and destination.')
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(2 if result['status'] == 'partial' else 0)


if __name__ == '__main__':
    main()
