import copy
import importlib.util
import json
import re
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location('pages_release_gate', Path(__file__).resolve().parents[1] / 'pages_release_gate.py')
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class PagesReleaseTests(unittest.TestCase):
    def test_publisher_serializes_without_interrupting_active_release(self):
        root = Path(__file__).resolve().parents[3]
        workflow = (root / '.github/workflows/pages.yml').read_text(encoding='utf-8')
        self.assertIn('cancel-in-progress: false', workflow)
        self.assertNotIn('cancel-in-progress: true', workflow)
        self.assertLess(workflow.index('pages_release_gate.py --verify-sha'), workflow.index('actions/upload-pages-artifact@'))

    def setUp(self):
        self.repo = 'The-825/breadcrumbs'
        self.sha = 'a' * 40
        self.parent = dict(name='Auto-merge agent PRs', path='.github/workflows/automerge.yml',
                           head_repository={'full_name': self.repo}, status='completed', conclusion='success',
                           run_started_at='2026-10-13T10:00:00Z', updated_at='2026-10-13T10:00:20Z')
        self.pull = dict(state='closed', merged_at='2026-10-13T10:00:10Z', merge_commit_sha=self.sha,
                         base={'ref': 'main', 'repo': {'full_name': self.repo}})

    def select(self, parent=None, pulls=None):
        return gate.select_release('workflow_run', 'refs/heads/main', self.repo, self.sha,
                                   self.parent if parent is None else parent,
                                   [self.pull] if pulls is None else pulls)

    def test_successful_observed_main_merge_pins_its_revision(self):
        result = self.select()
        self.assertTrue(result['publish'])
        self.assertEqual(self.sha, result['sha'])

    def test_skipped_gate_cannot_republish_an_older_merge(self):
        old = copy.deepcopy(self.pull)
        old['merged_at'] = '2026-10-13T09:00:00Z'
        self.assertFalse(self.select(pulls=[old])['publish'])
        self.assertFalse(self.select(pulls=[])['publish'])

    def test_failed_or_foreign_parent_and_similar_named_workflow_fail(self):
        for field, value in [('conclusion', 'failure'), ('status', 'in_progress'),
                             ('name', 'CI'), ('path', '.github/workflows/other.yml'),
                             ('head_repository', {'full_name': 'example/fork'})]:
            with self.subTest(field=field):
                parent = copy.deepcopy(self.parent)
                parent[field] = value
                self.assertFalse(self.select(parent=parent)['publish'])

    def test_unmerged_wrong_base_and_changed_main_revision_fail(self):
        for changes in [{'state': 'open'}, {'merged_at': None}, {'merge_commit_sha': 'b' * 40},
                        {'base': {'ref': 'preview', 'repo': {'full_name': self.repo}}},
                        {'base': {'ref': 'main', 'repo': {'full_name': 'example/fork'}}}]:
            with self.subTest(changes=changes):
                pull = dict(self.pull, **changes)
                self.assertFalse(self.select(pulls=[pull])['publish'])

    def test_bad_missing_and_reversed_timestamps_fail(self):
        for value in [None, 'invalid', '2026-10-13T11:00:00', '2026-10-13T11:00:00Z']:
            parent = dict(self.parent, run_started_at=value)
            self.assertFalse(self.select(parent=parent)['publish'])

    def test_manual_and_push_release_only_main(self):
        for event in ['push', 'workflow_dispatch']:
            self.assertTrue(gate.select_release(event, 'refs/heads/main', self.repo, self.sha)['publish'])
            self.assertFalse(gate.select_release(event, 'refs/heads/preview', self.repo, self.sha)['publish'])
        self.assertFalse(gate.select_release('pull_request', 'refs/heads/main', self.repo, self.sha)['publish'])


class PagesPathAndDedupeTests(unittest.TestCase):
    def setUp(self):
        self.repo = 'The-825/breadcrumbs'
        self.sha = 'a' * 40
        self.parent = dict(name='Auto-merge agent PRs', path='.github/workflows/automerge.yml',
                           head_repository={'full_name': self.repo}, status='completed', conclusion='success',
                           run_started_at='2026-10-13T10:00:00Z', updated_at='2026-10-13T10:00:20Z')
        self.pulls = [dict(state='closed', merged_at='2026-10-13T10:00:10Z', merge_commit_sha=self.sha,
                           base={'ref': 'main', 'repo': {'full_name': self.repo}})]

    def select(self, files, allow=(), ignore=()):
        return gate.select_release('workflow_run', 'refs/heads/main', self.repo, self.sha,
                                   self.parent, self.pulls, files, allow, ignore)

    def test_allow_list_publishes_only_site_content_merges(self):
        allow = ('site/**', 'docs/prompt-library.json')
        self.assertTrue(self.select(['site/app.js', 'README.md'], allow)['publish'])
        self.assertTrue(self.select(['docs/prompt-library.json'], allow)['publish'])
        self.assertFalse(self.select(['README.md', 'checklists/a.md'], allow)['publish'])
        self.assertFalse(self.select(['siteplan.md'], allow)['publish'])

    def test_ignore_list_skips_only_when_every_file_is_ignored(self):
        ignore = ('.github/**', 'README.md')
        self.assertFalse(self.select(['.github/workflows/x.yml', 'README.md'], ignore=ignore)['publish'])
        self.assertTrue(self.select(['.github/workflows/x.yml', 'site/app.js'], ignore=ignore)['publish'])

    def test_unknown_or_empty_file_list_publishes(self):
        for files in (None, []):
            self.assertTrue(self.select(files, allow=('site/**',))['publish'])

    def test_manual_and_push_releases_ignore_path_lists(self):
        for event in ('push', 'workflow_dispatch'):
            self.assertTrue(gate.select_release(event, 'refs/heads/main', self.repo, self.sha,
                                                None, (), ['README.md'], ('site/**',), ())['publish'])

    def test_already_published_needs_a_successful_deployment_for_the_same_commit(self):
        def api_for(deployments, statuses):
            def api(suffix):
                if suffix.startswith('deployments?'):
                    return deployments
                return statuses
            return api
        deployment = [{'id': 1, 'sha': self.sha}]
        self.assertTrue(gate.already_published(api_for(deployment, [{'state': 'success'}]), self.sha))
        self.assertFalse(gate.already_published(api_for(deployment, [{'state': 'in_progress'}]), self.sha))
        self.assertFalse(gate.already_published(api_for(deployment, [{'state': 'failure'}]), self.sha))
        self.assertFalse(gate.already_published(api_for(deployment, []), self.sha))
        self.assertFalse(gate.already_published(api_for([{'id': 1, 'sha': 'b' * 40}], [{'state': 'success'}]), self.sha))
        self.assertFalse(gate.already_published(api_for([], []), self.sha))

    def test_already_published_fails_open(self):
        def broken(_suffix):
            raise OSError('network down')
        self.assertFalse(gate.already_published(broken, self.sha))
        self.assertFalse(gate.already_published(broken, 'not-a-sha'))

    def test_workflow_path_lists_stay_in_step(self):
        root = Path(__file__).resolve().parents[3]
        workflow = (root / '.github/workflows/pages.yml').read_text(encoding='utf-8')
        pushed = json.loads(re.search(r'push:\s*\n\s*branches: \[main\]\s*\n\s*paths: (\[.*\])', workflow).group(1))
        block = re.search(r'PAGES_PUBLISH_PATHS: \|\n((?:\s{12}\S.*\n)+)', workflow).group(1)
        resolved = [line.strip() for line in block.splitlines()]
        self.assertEqual(sorted(pushed), sorted(resolved))
