"""Resolve a public Pages release from main and an observed approved merge.

Python 3 standard library only. Read-only GitHub API calls; no merge or deployment.
"""
from __future__ import annotations

import json
import argparse
import fnmatch
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen


def timestamp(value):
    if not isinstance(value, str):
        return None
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
        return result if result.tzinfo is not None else None
    except ValueError:
        return None


def path_matches(path, patterns):
    for pattern in patterns:
        if pattern.endswith('/**'):
            if path.startswith(pattern[:-2]):
                return True
        elif fnmatch.fnmatchcase(path, pattern):
            return True
    return False


def touches_published_content(files, allow=(), ignore=()):
    """Decide whether a merge changed anything the site is built from.

    allow lists the paths that feed the site; ignore lists paths that never do.
    An unknown or empty file list publishes, because a missed publish leaves a
    stale site with no red run to show it, while an extra publish costs a minute.
    """
    if not files:
        return True
    if allow:
        return any(path_matches(name, allow) for name in files)
    if ignore:
        return not all(path_matches(name, ignore) for name in files)
    return True


def select_release(event_name, ref, repository, main_sha, parent=None, merged_pulls=(),
                   changed_files=None, allow=(), ignore=()):
    def verdict(publish, reason):
        return dict(publish=publish, sha=main_sha if publish else '', reason=reason)

    if not re.fullmatch(r'[0-9a-f]{40}', str(main_sha)):
        return verdict(False, 'main revision is invalid')
    if event_name in {'push', 'workflow_dispatch'}:
        return verdict(ref == 'refs/heads/main', 'main release' if ref == 'refs/heads/main' else 'only main can be published')
    if event_name != 'workflow_run' or not isinstance(parent, dict):
        return verdict(False, 'unsupported trigger')
    if (parent.get('name') != 'Auto-merge agent PRs'
            or parent.get('path') != '.github/workflows/automerge.yml'
            or parent.get('head_repository', {}).get('full_name') != repository
            or parent.get('status') != 'completed' or parent.get('conclusion') != 'success'):
        return verdict(False, 'merge-gate run identity or result does not qualify')
    started, completed = timestamp(parent.get('run_started_at')), timestamp(parent.get('updated_at'))
    if started is None or completed is None or started > completed:
        return verdict(False, 'merge-gate run has no valid observation window')
    for pull in merged_pulls:
        merged = timestamp(pull.get('merged_at'))
        base = pull.get('base', {})
        if (pull.get('state') == 'closed' and merged is not None
                and started <= merged <= completed
                and pull.get('merge_commit_sha') == main_sha
                and base.get('ref') == 'main'
                and base.get('repo', {}).get('full_name') == repository):
            if not touches_published_content(changed_files, allow, ignore):
                return verdict(False, 'the merge changed no file the site is built from')
            return verdict(True, 'current main has a PR merged during the successful gate run')
    return verdict(False, 'no qualifying new main merge; leave the deployment alone')


COMMIT_FILE_LIMIT = 300


def patterns(name):
    return tuple(line.strip() for line in os.environ.get(name, '').splitlines() if line.strip())


def already_published(api, sha):
    """True when a successful github-pages deployment already exists for sha.

    Several gate runs finish for one merge, so the same commit reaches this job
    more than once. Any API failure answers False: a repeat deploy is harmless,
    a skipped one is not.
    """
    if not re.fullmatch(r'[0-9a-f]{40}', sha):
        return False
    try:
        for deployment in api(f'deployments?environment=github-pages&sha={sha}&per_page=10'):
            if deployment.get('sha') != sha:
                continue
            statuses = api(f"deployments/{deployment['id']}/statuses?per_page=1")
            if statuses and statuses[0].get('state') == 'success':
                return True
    except (OSError, ValueError, KeyError, TypeError):
        return False
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify-sha')
    parser.add_argument('--check-published')
    args = parser.parse_args()
    repository = os.environ['GITHUB_REPOSITORY']
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repository):
        raise ValueError('invalid repository identity')
    token = os.environ['GH_TOKEN']

    def api(suffix):
        request = Request(f'https://api.github.com/repos/{repository}/{suffix}', headers={
            'Authorization': f'Bearer {token}', 'Accept': 'application/vnd.github+json',
            'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'breadcrumbs-pages-release-gate'})
        with urlopen(request, timeout=30) as response:
            return json.load(response)

    def emit(**values):
        with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as output:
            for key, value in values.items():
                output.write(f'{key}={str(value).lower()}\n')

    event_name = os.environ['GITHUB_EVENT_NAME']
    main_sha = api('branches/main')['commit']['sha']
    if args.check_published:
        published = already_published(api, args.check_published)
        print(f'{args.check_published} already published: {published}')
        emit(published=published)
        return
    if args.verify_sha:
        if args.verify_sha != main_sha:
            # A newer main exists, so this build is stale. Publishing it would put an
            # older site over a newer one, and failing red only hides that a
            # republish is needed. Report it and let the workflow publish current main.
            print(f'main moved from {args.verify_sha} to {main_sha} during the build; skipping this deploy')
            emit(stale=True)
            return
        print('Pages artifact still matches current main')
        emit(stale=False)
        return
    parent, pulls, changed_files = None, [], None
    if event_name == 'workflow_run':
        event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf-8'))
        run_id = event.get('workflow_run', {}).get('id')
        if type(run_id) is not int or run_id <= 0:
            raise ValueError('missing triggering run identity')
        parent = api(f'actions/runs/{run_id}')
        pulls = api(f'commits/{main_sha}/pulls?per_page=100')
        try:
            files = [item['filename'] for item in api(f'commits/{main_sha}').get('files', [])]
        except (OSError, ValueError, KeyError, TypeError):
            files = None
        # The commit endpoint caps its file list, and a capped list proves nothing.
        changed_files = files if files is not None and len(files) < COMMIT_FILE_LIMIT else None
    result = select_release(event_name, os.environ['GITHUB_REF'], repository, main_sha, parent, pulls,
                            changed_files, patterns('PAGES_PUBLISH_PATHS'), patterns('PAGES_IGNORE_PATHS'))
    print(json.dumps(result))
    with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as output:
        output.write(f"publish={str(result['publish']).lower()}\nsha={result['sha']}\n")


if __name__ == '__main__':
    main()
