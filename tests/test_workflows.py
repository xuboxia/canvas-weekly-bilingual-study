import io
import json
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from archive_io import inside, verify
from canvas_sync import ScopedRedirect, sync_course
from import_materials import ingest
from study_files import classify, extract_zip, safe_name
from make_release import build


class Fixture:
    base = 'https://canvas.example.edu'
    requests = 0
    no_files = False
    locked = False

    def get(self, path):
        if path.endswith('/front_page'):
            return {'page_id':1, 'title':'Home', 'body':'<a href="/courses/77/files/4">Other course</a>'}
        if path.endswith('/pages/practice'):
            return {'title':'Final Exam', 'body':'<a href="/courses/30/files/8?verifier=temporary-value">Q</a>'}
        if path.endswith('/files/8'):
            return {'display_name':'practice.pdf', 'id':8, 'updated_at':'2026-03-01',
                    'url':'https://storage.example.edu/8?x=temporary-value',
                    'locked_for_user':self.locked}
        if path.endswith('/courses/30'):
            return {'name':'Practice'}
        raise AssertionError(path)

    def pages(self, path):
        if path.endswith('/modules') and not self.no_files:
            return [{'id':2, 'name':'Revision'}]
        if path.endswith('/items'):
            return [{'type':'Page','page_url':'practice','title':'Sample'},
                    {'type':'ExternalUrl','external_url':'https://external.example.edu/course?token=temporary-value'},
                    {'type':'File','content_id':10,'published':False}]
        return []

    def request(self, url):
        self.requests += 1
        response = io.BytesIO(b'%PDF-test')
        response.headers = {'Content-Type':'application/pdf'}
        return response


class NewFlows(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.client = Fixture()
        self.course = self.root / '30 - Practice'
        self.meta = self.course / '_Archive/metadata'

    def test_module_only_page_and_external_link_redaction(self):
        result = sync_course(self.client, 30, self.root)
        self.assertEqual(result['verified'], 1)
        self.assertEqual(result['external_links'], 1)
        for path in self.meta.glob('*.json'):
            self.assertNotIn('temporary-value', path.read_text())
        rows = json.loads((self.meta/'manifest.json').read_text())['resources']
        self.assertEqual([r['resource_id'] for r in rows], ['8'])
        self.assertEqual(rows[0]['role'], 'Final Exam')

    def test_edited_download_preserved_and_repaired(self):
        sync_course(self.client, 30, self.root)
        original = next((self.course/'Final Exam').iterdir())
        original.write_bytes(b'user notes')
        self.assertEqual(verify(self.course)['changed'], 1)
        sync_course(self.client, 30, self.root)
        self.assertEqual(verify(self.course)['status'], 'files_verified')
        self.assertEqual(original.read_bytes(), b'user notes')
        self.assertEqual(len(list(original.parent.iterdir())), 2)
        sync_course(self.client, 30, self.root)
        self.assertEqual(self.client.requests, 2)

    def test_no_items_not_reported_as_complete(self):
        self.client.no_files = True
        self.assertEqual(sync_course(self.client, 30, self.root)['status'], 'partial')

    def test_unavailable_file_counted(self):
        self.client.locked = True
        result = sync_course(self.client, 30, self.root)
        self.assertEqual(result['gaps'], 1)
        self.assertEqual(result['verified'], 0)
        self.assertEqual(self.client.requests, 0)

    def test_redirect_does_not_downgrade(self):
        with self.assertRaises(ValueError):
            ScopedRedirect().redirect_request(urllib.request.Request(self.client.base),None,302,'',{},'http://localhost/b')

    def test_upload_folder_repeated_import_and_validation(self):
        source = self.root/'Batch'
        source.mkdir()
        (source/'课件.pdf').write_bytes(b'%PDF-page')
        (source/'Session 1.vtt').write_text('WEBVTT')
        (source/'MST.pdf').write_bytes(b'%PDF-mid')
        (source/'cookies.txt').write_text('private')
        (source/'tutorial.ipynb').write_text('{}')
        (source/'past paper.pdf').write_bytes(b'%PDF-past')
        for _ in range(2):
            with patch('urllib.request.urlopen', side_effect=AssertionError('No network')):
                result = ingest([source], 'My course', self.root/'Out')
            self.assertEqual(result['verified'],4)
            self.assertEqual(result['scope'], 'selected_files_only')
            self.assertEqual(result['skipped'],2)
            for key in ['Transcripts','Slides','Final Exam','Tutorials']:
                self.assertEqual(result['by_folder'][key],1)
        course = self.root/'Out'/'My course'
        manifest=(course/'_Archive/metadata/uploads.json').read_text()
        self.assertNotIn(str(self.root),manifest)
        self.assertNotIn('cookies',manifest)
        next((course/'Transcripts').iterdir()).unlink()
        self.assertEqual(verify(course,'uploads.json')['missing'],1)

    def test_canvas_export_keeps_sources_separate(self):
        export=self.root/'archive.imscc'
        with zipfile.ZipFile(export,'w') as z:
            z.writestr('web_resources/Week 1/lecture.pdf',b'%PDF-hello')
            z.writestr('web_resources/Final Exam/answers.pdf',b'%PDF-test')
        self.assertEqual(ingest([export],'Course',self.root/'Out')['verified'],2)
        self.assertTrue(export.exists())
        self.assertFalse((self.root/'Out/Course/_Archive/metadata/manifest.json').exists())
        self.assertTrue((self.root/'Out/Course/_Archive/metadata/uploads.json').is_file())

    def test_unsafe_archives_and_output_symlinks(self):
        archive=self.root/'demo.zip'
        target=self.root/'real'
        target.mkdir()
        (self.root/'link').symlink_to(target, target_is_directory=True)
        with self.assertRaises(ValueError):
            inside(self.root,'../outside')
        with self.assertRaises(ValueError):
            inside(self.root,'link/other')
        with zipfile.ZipFile(archive,'w') as z:
            z.writestr('link/copy.txt','not a valid destination')
        with self.assertRaises(ValueError):
            extract_zip(archive,self.root)
        self.assertFalse(list(target.iterdir()))
        with self.assertRaises(ValueError):
            ingest([target],'x',target)

    def test_utf8_names_and_subtitles(self):
        self.assertLess(len(safe_name('投'*140+'.pdf').encode()),180)
        self.assertEqual(classify('第一周讲义.pdf'),'Slides')
        self.assertEqual(classify('lecture.srt'),'Transcripts')
        self.assertEqual(classify('辅导课练习.docx'),'Tutorials')

    def test_private_attachments_excluded_from_published_skill(self):
        info = build(self.root)
        self.assertEqual(build(self.root)['sha256'],info['sha256'])
        with zipfile.ZipFile(self.root/info['file']) as z:
            root='canvas-weekly-bilingual-study/'
            self.assertTrue(all(path.startswith(root) for path in z.namelist()))
            skill = z.read(root+'SKILL.md').decode()
            self.assertTrue(skill.startswith('---\nname: canvas-weekly-bilingual-study\n'))
            self.assertIn('Claude Code',skill)
            self.assertIn(root+'scripts/import_materials.py',z.namelist())
            self.assertFalse(any('manifest.json' in p or 'uploads.json' in p or '__pycache__' in p for p in z.namelist()))
