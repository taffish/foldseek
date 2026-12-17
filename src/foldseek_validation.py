"""Read-only FOLDSEEK recipe and full-library checks; usable on the host and in the image."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import urlsplit

SCHEMA = 'taffish.foldseek.recipe.v1'
APP_RELEASE = '11-r2'
# Both packaging revisions share the same database layout and discovery root.
READABLE_RELEASES = ('11-r1', APP_RELEASE)
RESERVED = {'manifest.json', 'READY', 'recipe.json', 'RESOURCE_LICENSE.txt'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024**2), b''):
            h.update(block)
    return h.hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


def safe_name(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}', value)
            and '..' not in value, 'unsafe resource ID, version or filename')
    return value


def regular(path):
    require(not path.is_symlink() and stat.S_ISREG(path.lstat().st_mode), 'not a regular non-symlink file: ' + str(path))


def directory(path, writable=False):
    require(path.is_absolute() and path.is_dir() and not path.is_symlink() and path.resolve() == path,
            'root must be an existing absolute physical directory: ' + str(path))
    require(not path.stat().st_mode & 0o022, 'root must not be group/world writable')
    if writable:
        require(path.stat().st_uid == os.geteuid() and os.access(path, os.W_OK),
                'installer must own and be able to write root')


def no_duplicates(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate JSON key')
    return obj


def recipe_load(path):
    regular(path)
    require(path.stat().st_size <= 1024**2, 'recipe exceeds 1 MiB')
    recipe = json.loads(path.read_text('utf-8'), object_pairs_hook=no_duplicates)
    require(isinstance(recipe, dict), 'recipe must be a JSON object')
    require(recipe.get('schema') == SCHEMA, 'unsupported recipe schema')
    require(set(recipe).issubset({'schema', 'id', 'version', 'source', 'license', 'files', 'kind', 'entry'}), 'unknown recipe field')
    require(recipe.get('kind') in ('database', 'model'), 'choose database or model')
    safe_name(recipe['entry'])
    for key in ('id', 'version'):
        require('--' not in safe_name(recipe[key]), 'double hyphen reserved for ID separator')
    safe_name(recipe['id'] + '--' + recipe['version'])
    require(recipe['id'].lower() != 'all', 'select one fixed resource, not all')
    for field in ('source', 'license'):
        require(isinstance(recipe.get(field), str) and recipe[field].strip()
                and len(recipe[field]) <= 1024**2, 'source and license/permission notice required')
    require(isinstance(recipe.get('files'), list) and recipe['files'], 'explicit files required')
    outputs = set()
    for item in recipe['files']:
        require(isinstance(item, dict), 'recipe file must be a JSON object')
        require(set(item).issubset({'name', 'url', 'sha256', 'size', 'archive'}), 'unknown recipe file field')
        filename = safe_name(item['name'])
        require(filename not in outputs | RESERVED, 'duplicate/reserved output filename')
        url = urlsplit(item['url'])
        require(url.scheme == 'https' and url.hostname and '@' not in url.netloc and not url.fragment
                and not url.query and not re.search(r'[\s\\{}\[\]]', item['url']),
                'public HTTPS URL without credentials or fragments required')
        require(isinstance(item.get('sha256'), str) and re.fullmatch('[0-9a-f]{64}', item['sha256']), 'SHA256 required')
        require(type(item.get('size')) is int and item['size'] > 0, 'positive exact file size required')
        outputs.add(filename)
        require(type(item.get('archive', False)) is bool, 'archive must be a boolean')
    return recipe


def verify(member, unit, recipe_hash=None):
    directory(member)
    require(stat.S_IMODE(member.stat().st_mode) == 0o755, 'member directory permission drift')
    for name in ('manifest.json', 'READY'):
        regular(member / name)
        require(stat.S_IMODE((member / name).stat().st_mode) == 0o644, 'manifest/READY permission drift')
    require((member / 'READY').read_text().strip() == sha(member / 'manifest.json'), 'READY/manifest mismatch')
    record = json.loads((member / 'manifest.json').read_text(), object_pairs_hook=no_duplicates)
    require(isinstance(record, dict), 'manifest must be a JSON object')
    require(record.get('schema') == 'taffish.foldseek.db.v1' and record.get('resource') == unit,
            'member schema/ID mismatch')
    require(record.get('app_release') in READABLE_RELEASES, 'unsupported resource app release')
    require(recipe_hash is None or record.get('recipe_sha256') == recipe_hash, 'existing ID has a different recipe; use a new version')
    expected = {'manifest.json', 'READY'}
    inventory = {}
    require(isinstance(record.get('files'), list) and record['files'], 'empty inventory')
    for item in record['files']:
        require(isinstance(item, dict), 'inventory entry must be a JSON object')
        name = safe_name(item['name'])
        require(name not in expected, 'duplicate inventory entry')
        path = member / name
        regular(path)
        require(path.stat().st_nlink == 1, 'unexpected hard link')
        require(stat.S_IMODE(path.stat().st_mode) == 0o644, 'member file permission drift: ' + name)
        require(path.stat().st_size == item['size'] and sha(path) == item['sha256'], 'checksum/size mismatch: ' + name)
        expected.add(name)
        inventory[name] = item
    require({'recipe.json', 'RESOURCE_LICENSE.txt'}.issubset(expected), 'recipe/license inventory missing')
    require({p.name for p in member.iterdir()} == expected, 'unexpected/missing member files')
    recipe = recipe_load(member / 'recipe.json')
    require(hashlib.sha256(canonical(recipe)).hexdigest() == record['recipe_sha256'], 'recipe identity mismatch')
    require(recipe['id'] + '--' + recipe['version'] == unit, 'recipe/member ID mismatch')
    payload = set(inventory) - RESERVED
    require(payload, 'missing payload')
    for f in recipe['files']:
        if f.get('archive'):
            continue
        require(f['name'] in payload and (inventory[f['name']]['size'], inventory[f['name']]['sha256']) ==
                (f['size'], f['sha256']), 'source file differs from recipe: ' + f['name'])
    if not any(f.get('archive') for f in recipe['files']):
        require(payload == {f['name'] for f in recipe['files']}, 'unexpected payload')
    entry = recipe['entry']
    if recipe['kind'] == 'model':
        require(entry in payload and entry.endswith('.gguf'), 'missing GGUF model')
        with (member / entry).open('rb') as model:
            require(model.read(4) == b'GGUF', 'expected GGUF format')
    else:
        for suffix, dbtype in (('', 0), ('_ss', 0), ('_h', 12), ('_ca', 101)):
            base = entry + suffix
            for ext in ('.dbtype', '.index', '' if base in payload else '.0'):
                name = base + ext
                require(name in payload and inventory[name]['size'] > 0, 'missing/empty database item: ' + name)
            typ = member / (base + '.dbtype')
            require(typ.stat().st_size == 4 and int.from_bytes(typ.read_bytes()[:2], 'little') == dbtype,
                    'unexpected database type: ' + base)
    require((member / 'RESOURCE_LICENSE.txt').read_text() == recipe['source'] + '\n\n' + recipe['license'] + '\n',
            'resource license notice differs from recipe')
    return record


def verify_root(root, *, allow_empty=False):
    directory(root)
    records = {p.name: verify(p, safe_name(p.name)) for p in sorted(root.iterdir()) if not p.name.startswith('.')}
    require(records or allow_empty, 'no complete visible resources in ' + str(root))
    return records


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 2, 'expected one prepared resource root')
        verify_root(Path(sys.argv[1]))
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as error:
        sys.exit('foldseek resource verification failed: ' + str(error))
