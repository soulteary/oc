#!/usr/bin/env python3
"""Prevent an OC release from inheriting MinIO's update/upload/publish channels."""
from pathlib import Path
import re
import json
import sys
from check_budgets import budgets

# Published tag sources are fixed independently of the compatibility manifest.
REVIEWED_STORAGE_SDK_SOURCES = {
    'v7.3.1': 'c11549d350d8d1f7474bc26037616e912f344c15',
    'v7.3.2': 'afb5be789cad5dda6c5daeffb227e5ea1724888c',
    'v7.3.3': '70b819202824a55ca4bf8a3e0652f2e5f648ef73',
    'v7.3.4': 'd3b12ac844759f41f5dc091dfdb141c3ce9f297e',
    'v7.3.6': 'b74a479558fcd39db3b30027e7dc3d8a454051f3',
}

root = Path(__file__).resolve().parents[1]
files = [root / p for p in (
    'cmd/update-main.go', 'cmd/main.go', 'cmd/admin-subnet-health.go',
    '.goreleaser.yml', 'Makefile', 'Dockerfile', 'Dockerfile.dev',
    'Dockerfile.release', 'docker-buildx.sh',
)]
failures = []
for path in files:
    text = path.read_text()
    if re.search(r'dl\.min(?:io)?\.io|subnet\.min\.io|minio/mc|inconshreveable/go-update', text):
        failures.append(f'{path.relative_to(root)} references a retired external channel')
for name in ('Dockerfile', 'Dockerfile.dev', 'Dockerfile.release'):
    if 'ENTRYPOINT ["oc"]' not in (root / name).read_text():
        failures.append(f'{name} does not run OC')
mod = (root / 'go.mod').read_text()
if re.search(r'^replace\b', mod, re.M):
    failures.append('go.mod must not depend on development replacements')
support = json.loads((root / 'docs/compatibility.json').read_text())
def required_version(module):
    matches = re.findall(r'^\s*' + re.escape(module) + r'\s+(\S+)\s*(?://.*)?$', mod, re.M)
    return matches[0] if len(matches) == 1 else None

toolchain = re.search(r'^go\s+(\S+)\s*$', mod, re.M)
if required_version('github.com/soulteary/otterio') != support['otterioSDK'] or not toolchain or toolchain.group(1) != support['goToolchain']:
    failures.append('compatibility manifest differs from the pinned dependencies')
storage_sdk = support.get('storageSDK', {})
if storage_sdk.get('module') != 'github.com/soulteary/otterio-sdk/v7' or required_version(storage_sdk.get('module', '')) != storage_sdk.get('version'):
    failures.append('storage SDK differs from the reviewed compatibility manifest')
if not re.fullmatch(r'[0-9a-f]{40}', storage_sdk.get('source', '')):
    failures.append('compatibility manifest requires the full storage SDK source SHA')
elif storage_sdk['source'] != REVIEWED_STORAGE_SDK_SOURCES.get(storage_sdk.get('version')):
    failures.append('storage SDK source does not match the reviewed release')
kits = support.get('otterioKits', {})
if set(kits) != {'github.com/soulteary/otterio-kits/crc64nvme', 'github.com/soulteary/otterio-kits/md5-simd'} or any(required_version(module) != version for module, version in kits.items()):
    failures.append('OtterIO kits differ from the reviewed compatibility manifest')
framework = support['cliFramework']
if framework['module'] != 'github.com/urfave/cli/v3' or required_version(framework['module']) != framework['version']:
    failures.append('CLI framework differs from the reviewed compatibility manifest')
if re.search(r'github\.com/minio/cli(?:/v\d+)?\s', mod):
    failures.append('go.mod retains the retired CLI framework')
for path in root.rglob('*.go'):
    text = path.read_text(encoding='utf-8')
    if re.search(r'"github\.com/minio/cli(?:/v\d+)?"', text):
        failures.append(f'{path.relative_to(root)} imports the retired CLI framework')
    if re.search(r'"github\.com/minio/(?:minio-go/v7|crc64nvme|md5-simd)(?:/[^"\s]*)?"', text):
        failures.append(f'{path.relative_to(root)} imports a retired storage SDK or kit')
source = support.get('otterioSource', '')
if not re.fullmatch(r'[0-9a-f]{40}', source):
    failures.append('compatibility manifest requires the full OtterIO source SHA')
elif re.search(r'-[0-9a-f]{12}$', support['otterioSDK']) and not support['otterioSDK'].endswith('-' + source[:12]):
    failures.append('OtterIO module version does not match the recorded source SHA')
try:
    budgets()
except (ValueError, TypeError, KeyError) as error:
    failures.append('invalid compatibility budgets: ' + str(error))
script = (root / 'buildscripts/cross-compile.sh').read_text()
targets = re.search(r'SUPPORTED_OSARCH="([^"]+)"', script).group(1).split()
if sorted(targets) != sorted(support['crossCompileTargets']):
    failures.append('cross-compilation targets differ from the compatibility manifest')
for patch in support['requiredServerPatches']:
    if not (root / patch).is_file():
        failures.append('compatibility manifest references a missing server patch')
if failures:
    print('\n'.join(failures), file=sys.stderr)
    sys.exit(1)
print('OC release boundaries verified')
