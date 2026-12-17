"""Each mode is a separate, network-free test in a disposable work directory."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def call(*args, negative=False):
    proc = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if bool(proc.returncode) != negative:
        print('stage=%r exit=%d' % (args, proc.returncode), file=sys.stderr)
        sys.stderr.buffer.write(proc.stdout[-4096:])
        raise SystemExit(proc.returncode or 1)
    return proc.stdout


def fs(*args):
    return call('foldseek', *args)


def check(condition, message):
    if not condition:
        sys.exit('foldseek smoke: ' + message)


def recipe(directory):
    files = []
    for item in sorted(directory.glob('ref*')):
        files.append(dict(name=item.name, size=item.stat().st_size,
                          sha256=hashlib.sha256(item.read_bytes()).hexdigest(),
                          url='https://example.org/' + item.name))
    return dict(schema='taffish.foldseek.recipe.v1', kind='database', id='tiny',
                version='1', entry='ref', source='Synthetic fixture', license='CC0', files=files)


def test(mode):
    if mode == 'help':
        check(b'foldseek Version: b853a934220a12e4a1815dbc7640b88dc9f17c75' in fs('-h'), 'top help')
        for module in ('easy-search createdb databases easy-cluster easy-rbh easy-multimersearch '
                       'easy-multimercluster convertalis convert2pdb createmultimerreport '
                       'createindex createclusearchdb structty').split():
            check(('usage: foldseek ' + module).encode() in fs(module, '-h'), module)
        check(call('bash', '-c', 'printf ok') == b'ok', 'bash')
        return

    data=''.join('ATOM  %5d %-4s ALA A%4d    %8.3f%8.3f%8.3f  1.00 20.00          %2s\n'%(3*(i-1)+j+1,' '+n,i,3.8*i+d,y,0,n[0]) for i in range(1,21) for j,(n,d,y) in enumerate([('N',0.,0.),('CA',1.5,0.),('C',2.5,1.)]))+'TER\nEND\n'
    Path('target').mkdir()
    Path('q1.pdb').write_text(data)
    Path('target/t1.pdb').write_text(data)
    one = ['--threads', '1']
    small = one + ['-s', '1.0']
    if mode == 'cluster':
        Path('target/t2.pdb').write_text(data)
        fs('easy-cluster', 'target', 'cl', 'tmp', *small)
        pairs = Path('cl_cluster.tsv').read_text().splitlines()
        check({row.split('\t')[1] for row in pairs} == {'t1', 't2'}, 'cluster membership')
        for suffix in ('rep_seq', 'all_seqs'):
            check(Path('cl_' + suffix + '.fasta').read_text().startswith('>'), suffix)
        return
    if mode == 'html':
        label = 'demo"中文&'
        Path(label + '.pdb').write_text(data)
        fs('easy-search', label + '.pdb', 'target', 'report.html', 'tmp', '--format-mode', '3', *small)
        report = Path('report.html').read_text()
        rows = json.loads(report.rsplit('<div id="data" style="display: none;">', 1)[1].split('</div>')[0])
        check(rows[0]['query']['header'] == label, 'literal query')
        check(rows[0]['results'][0]['alignments'][0]['target'] == 't1', 'HTML target')
        return
    if mode in ('search', 'rbh'):
        fs('easy-' + mode, 'q1.pdb', 'target', 'result.m8', 'tmp', *small)
    elif mode == 'database':
        fs('createdb', 'q1.pdb', 'query', *one)
        fs('createdb', 'target', 'ref', *one)
        fs('search', 'query', 'ref', 'aln', 'tmp', *small)
        fs('convertalis', 'query', 'ref', 'aln', 'result.m8', *one)
        fs('convert2pdb', 'ref', 'out.pdb', *one)
        check('ATOM' in Path('out.pdb').read_text(), 'PDB output')
    elif mode == 'resource':
        check(call('foldseek-resource', '--version').strip() == b'foldseek-resource 11-r2', 'helper release')
        fs('createdb', 'target', 'ref', *one)
        Path('recipe.json').write_text(json.dumps(recipe(Path.cwd())))
        root = Path.cwd() / 'root'
        root.mkdir(mode=0o755)
        opts = ['--resource-root', str(root)]
        install = ['foldseek-resource', 'install', *opts, '--recipe', 'recipe.json',
                   '--rights-reviewed', '--source-dir', '.', '--reserve-gb', '0']
        call(*install, '--dry-run')
        call(*install)
        check(b'already complete' in call(*install), 'resource reuse')
        record = json.loads(call('foldseek-resource', 'verify', *opts, '--id', 'tiny--1'))
        check(record['app_release'] == '11-r2', 'new member release')
        (root / 'tiny--1/ref').write_text('altered')
        check(b'checksum' in call(*install, negative=True), 'resource integrity')
        return
    else:
        sys.exit('unknown smoke mode')
    fields = Path('result.m8').read_text().splitlines()[0].split('\t')
    check(fields[:2] == ['q1', 't1'] and len(fields) >= 12, 'tabular match')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='foldseek-', dir='/tmp') as scratch:
        os.chdir(scratch)
        try:
            test(sys.argv[1])
        finally:
            os.chdir('/tmp')
    print('PASS', sys.argv[1])
