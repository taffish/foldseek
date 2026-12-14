# taf-foldseek

Compare structures from local files, cluster them, or inspect a match in an offline
report. This CPU package is **Foldseek 11-r1** (upstream
[11-b853a93](https://github.com/steineggerlab/foldseek/releases/tag/11-b853a93)).
It includes the upstream command suite, terminal viewer and a separate, opt-in
library helper. No reference database or model weights are bundled.

## Install and start

After this version reaches the public index, use a current TAFFISH installation:

```sh
taf update
taf install foldseek 11-r1
taf-foldseek --help
taf-foldseek --version
taf-foldseek foldseek version
taf-foldseek foldseek easy-search -h
```

The first version command reports the wrapper release; the second prints
`b853a934220a12e4a1815dbc7640b88dc9f17c75`. The commit alone does not identify the
two report fixes below. `taf-foldseek -- -h` is native top-level help.
Always include `foldseek` before a module: command mode treats a bare name
as an executable. `--compile` previews the generated shell, including local paths.

Run inside a writable project directory with the required files. Use new output
names and a different empty scratch directory for every job. Existing results
can be overwritten; scratch files can be changed, removed or left behind after
failure. Keep backups and do not reuse input paths for output.

```sh
taf-foldseek foldseek easy-search query.pdb target.pdb hits.tsv scratch --threads 1
taf-foldseek foldseek easy-search query.pdb target.pdb report.html tmp-report --format-mode 3 --threads 1
taf-foldseek foldseek createdb structures ref --threads 1
taf-foldseek foldseek easy-search query.pdb ref matches.tsv tmp-db --threads 1
taf-foldseek foldseek easy-cluster structures groups tmp-cluster --threads 1
taf-foldseek foldseek easy-rbh queries structures pairs.tsv tmp-pairs --threads 1
```

Here `structures` and `queries` are input folders. The file workflows also accept
mmCIF; see each module's help for compressed files and other formats. `ref` is
a database **prefix**: keep all its companion files together. A default match
file has tab-separated rows without a header and can be empty. Clustering
produces `groups_cluster.tsv`, `groups_rep_seq.fasta` and `groups_all_seqs.fasta`.
The suffix does not select a format. Limit workers to your allocation.

The wrapper passes arguments through a shell. Preserve the inner quotes for a
path with spaces, including an output path:

```sh
taf-foldseek foldseek easy-search query.pdb "'target structures'" "'hits with spaces.tsv'" "'temp space'" --threads 1
```

Use trusted input paths, avoid shell punctuation, and use short identifiers
without whitespace: Foldseek can take just the first word of a name. Quoting a
path does not change that identifier rule. Keep original labels in a separate
mapping if needed. The bundled [interface](docs/interface.cwl) describes the
two single-file tasks and selected information commands, not every native option.
Check user-selected files directly; there is no automatic CWL collection here.

## Viewing results

Open a trusted `report.html` directly in a modern browser. No service, port,
credentials or upload are needed. Select **Graphical** or **Numeric**, then
expand **Alignment** at the right of a row. The structure panel uses WebGL;
drag to rotate, use reset to restore the view, and use **Save PDB** or **Save
image** (PNG) for a local export. Wait for rendering to finish. If blocked,
check browser download permissions, WebGL and memory; fullscreen uses the
upstream lower export scale. The synthetic test pair is a straight trace,
not a folded example. Narrow screens may need horizontal scrolling. Tabs
capitalize names for display. The toolbar may lack a decorative background
texture offline. The report embeds input information: share it only as permitted.
Close the tab when done. The public search server is a separate service.

StrucTTY can reopen a local result from a real ANSI terminal. Use the same
query and target as for `hits.tsv` above. Press `q` to quit. In a job without
a TTY generate HTML instead.

```sh
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-t --env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-t --env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
```

## Optional databases and models

Structure-file work does not require external resources. `taf-foldseek foldseek
databases -h` lists the native catalog, including TED and TED50. Running the
native downloader itself can contact third parties and write very large or
changing snapshots. It is not an immutable installation or proof of integrity.
Never run it against the shared library. Use a separate, writable project
directory for authorized acquisition, conversion and index construction.

### Prepare one immutable member

Choose one existing database snapshot or one converted model, not a floating
catalog name. Obtain the provider's manifest independently and compare digests
before endorsing a recipe. Use a new version for any changed data or terms.
The helper verifies bytes and basic layout, not provenance, scientific fitness,
format compatibility across releases or completeness of an upstream catalog.

For a local example, start with **only** the files from `createdb` under the
prefix `ref` above. Put them in a dedicated folder named `snapshot`. The
following builds a local-only recipe with reserved example URLs. Replace the
source and license notices with the real, reviewed ones. Never use those URLs
for download. Required host utilities for this example: Python 3 and a shell.

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
files = []
for p in sorted(Path("snapshot").glob("ref*")):
    if p.is_symlink() or not p.is_file():
        raise ValueError(str(p))
    digest = hashlib.sha256()
    with p.open("rb") as stream:
        for part in iter(lambda: stream.read(8388608), b""):
            digest.update(part)
    files.append(dict(name=p.name, size=p.stat().st_size, sha256=digest.hexdigest(),
                      url="https://example.org/" + p.name))
with open("recipe.json", "x") as out:
    json.dump(dict(schema="taffish.foldseek.recipe.v1", id="local", version="1",
                   kind="database", entry="ref", source="Local createdb snapshot",
                   license="Replace with the actual resource terms before installation",
                   files=files), out)
PY
```

Use one public HTTPS URL per file, without credentials, tokens, query strings or
fragments. The exact positive byte size and lowercase SHA-256 are mandatory even
for offline import. Use letters, digits, underscores, dots and hyphens in flat
names, starting with a letter or digit; avoid `..` and reserve `--` for separating
ID and version. Use a unique `id--version` of at most 101 characters.
Keep the JSON under 1 MiB. Include **all** files needed by the snapshot,
including all numbered shards, source, lookup and optional indexes. The base,
`_ss`, `_h` and `_ca` prefixes need data (or shard zero), index and type files.
No symlinks. The helper checks these markers but cannot infer missing later
shards; verify the distributor's complete file list. A model uses `kind: model`
and the actual `.gguf` filename as `entry`; a GGUF header is not an inference
test. Pass the verified local model path to the applicable native option.
An optional boolean `archive: true` requests a flat tar.gz with regular files;
`model/prostt5-f16.gguf` is also recognized and flattened. Nested trees, links
and collisions are refused. For other layouts use a reviewed, flat local snapshot.

Use a dedicated physical directory owned by the installer, mode 0700 for
personal use or 0755 for a public site library. Do not give other users write
access. Keep it on a filesystem with working advisory locks and same-directory
rename. Do not use `/tmp` for persistent data. For this example, choose a new
project subdirectory in your current, writable, mounted folder. Use a simple
physical path without spaces for the setup commands below.

```sh
mkdir -m 700 foldseek-store
library="$(pwd -P)/foldseek-store"
export TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT=0
taf-foldseek foldseek-resource install --help
taf-foldseek foldseek-resource install --recipe recipe.json --resource-root "$library" --source-dir snapshot --rights-reviewed --dry-run
taf-foldseek foldseek-resource install --recipe recipe.json --resource-root "$library" --source-dir snapshot --rights-reviewed
taf-foldseek foldseek-resource verify --resource-root "$library" --id local--1
unset TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT
export TAFFISH_FOLDSEEK_RESOURCE_PATH="$library"
taf-foldseek foldseek-resource list --resource-root /resources/foldseek
taf-foldseek foldseek easy-search query.pdb /resources/foldseek/local--1/ref shared.tsv tmp-shared --threads 1
```

Only pass `--rights-reviewed` after checking acquisition and intended use.
For a reviewed recipe with real HTTPS sources, replace `--source-dir snapshot`
with `--allow-download`. Do not combine them. Dry-run checks the recipe and
shows the transfer plan; it does not test network access, free space, mounts or
payloads. Budget for cached transfers, unpacking, the complete installed copy
and separate job scratch. `--reserve-gb` adds a 10 GiB default reserve; increase
it for large archives. Some native snapshots need hundreds of GB.

The installer locks the root and checks all visible members. It verifies
payloads in private staging, writes the recipe, resource notice, manifest
and READY checksum, then promotes without replacing an existing member.
Re-running an identical recipe reuses a verified member. Failed transfers can
leave private `.downloads` files (0700 directory). Retry the same recipe to
resume if supported by the host; otherwise supply matching files offline.
After an interruption, check the exit message and verify the destination
before retrying. A complete member can coexist with a cache cleanup error.

No force switch or automatic deletion of old staging areas is provided.
For a damaged member, cache or orphan, stop concurrent use, retain logs,
back up the exact item and move only that item outside the library for
inspection. Check the source digest and permissions before reinstalling.
Never clear the parent directory or edit READY to bypass verification.

### Share and mount

A site administrator can prepare a permitted snapshot once, using the same
procedure under the service account that owns a dedicated site root. Use an
explicit writable bind during setup, then expose the library read-only to
ordinary users. Published member directories are 0755 and files 0644; restrict
access at the parent and mount when needed. Keep private material out of this
tree. The installer lock is not a defense against untrusted writers.
Use a separate site path outside project/home mounts; a read-only alias does
not remove other writable views of the same host files.

Automatic discovery uses the first match, in this order:

1. `TAFFISH_FOLDSEEK_RESOURCE_PATH` (explicit absolute host path).
2. Personal path `$HOME/.local/share/taffish/resources/foldseek/11`.
3. Site-wide `/usr/local/share/taffish/resources/foldseek/11`.
4. Site fallback `/opt/taffish/resources/foldseek/11`.

An explicit invalid path or a damaged higher-priority root fails closed. No
discovered root is needed for plain file use. Verification reads all visible
members on each launch and needs host Python 3; it can be expensive. For
setup, unrelated jobs or manual binding set
`TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT=0`. Avoid commas, colons and symlinked
parents. No member or program argument is selected automatically.

The same helper runs with Docker, Podman or Apptainer. For automatic mounts
set `TAFFISH_CONTAINER_BACKEND` to the desired backend and run the list
command above. Manual fallback for a verified root on a host path without
spaces (use one line, not all three):

```sh
export TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT=0
TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-v $library:/resources/foldseek:ro" taf-foldseek foldseek-resource list --resource-root /resources/foldseek
TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-v $library:/resources/foldseek:ro" taf-foldseek foldseek-resource list --resource-root /resources/foldseek
TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--bind $library:/resources/foldseek:ro" taf-foldseek foldseek-resource list --resource-root /resources/foldseek
unset TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT
```

For administrator installation outside the project, use that backend's
same bind pattern with `:rw` instead of `:ro` and the install command with
`--resource-root /resources/foldseek`, discovery off. Keep the recipe and
local source in the project. Return to read-only after installation.
Check file sharing in Docker Desktop or the Podman VM and local policy for
Apptainer binds. Use the host UID/GID; rootless Podman must support keep-id.
Never weaken host security to work around a mount failure.

### Rights and limits

Check separate resource licenses, attribution, access restrictions, commercial
use and redistribution for **each** version, including converted weights,
derived clusters and underlying data. The software license is not permission
to mirror or share those resources. Consult the provider, for example the
[wwPDB usage policy](https://www.wwpdb.org/about/usage-policies) or
[ProstT5 model card](https://huggingface.co/Rostlab/ProstT5); do not assume a
derived archive has identical terms. If approval, login or individual assent
is required, use the provider's normal acquisition route and personal storage
only where permitted. No credentials or acceptance flow are managed here.

## Platform and upgrade notes

| Capability | Docker | Podman | Apptainer |
|---|---|---|---|
| CPU commands, HTML generation, resource helper | Host UID:GID | Rootless keep-id | Native user, SIF |
| Library consumption | Read-only volume | Read-only volume | Read-only bind |
| Terminal viewer | Add `-t` | Add `-t` | Use an interactive terminal |
| GPU, MPI, hosted service | Not included | Not included | Not included |

The image is `ghcr.io/taffish/foldseek:11-r1` for Linux amd64 (AVX2 required)
and Linux arm64. Use native execution. Keep the project and temporary area
writable even with a read-only image. After fetching the image, local structure
comparisons and prepared resources do not require a network connection.
Network isolation is a backend policy; native online commands are not disabled.

Before replacing release 10, read the [upstream migration notes](https://github.com/steineggerlab/foldseek/releases/tag/11-b853a93).
Recheck multimer filtering, changed report columns, the removed cluster report,
interface extraction, model identifiers and PDB export names. Review downstream
parsers before reusing old scripts. The new LoL-align output does not have the
usual interpretation of the last two tabular columns. Use the upstream guide
for those fields. The wrapper does not emulate old options or change defaults.

## Source, validation and citation

Build from the repository root using [docker/Dockerfile](docker/Dockerfile).
It checks the [exact upstream source archive](https://codeload.github.com/steineggerlab/foldseek/tar.gz/b853a934220a12e4a1815dbc7640b88dc9f17c75)
against SHA-256 `24ccb4e64a36f36d127d35662a968392dc47219ce5bec04fe833735e6a9f39dd`.
This is a **modified build**, not the official release binary.
The [report patch](docker/patches/html-labels.patch) dated 2026-12-13
escapes query, target and database labels in embedded JSON and uses the
existing query label instead of an undefined variable for the PNG filename.
It does not change alignment, scoring, image scale or rendering. For reports
made with an older executable, regenerate from the original inputs.
The base image is digest-pinned; Alpine package revisions can change.
See `/opt/foldseek` for the upstream license, notices, patch and package lists.

For maintenance run `taf check`, build the wrapper with `taf build`, and
run the declared smoke commands independently offline on both native platforms.
Exercise the wrapper on mounted files, verify sharing, compare ordinary output
with the matching official build and open both ordinary and quoted-label
reports. The tiny synthetic inputs check execution and file behavior, not
scientific accuracy. Production-scale catalog downloads, trained model
inference, GPU runs and third-party services are outside this validation.

The wrapper is [Apache-2.0](LICENSE). Foldseek and the modified Foldseek files
are under the [upstream GPL-3.0 license](https://github.com/steineggerlab/foldseek/blob/b853a934220a12e4a1815dbc7640b88dc9f17c75/LICENSE.md).
Preserve corresponding source, build instructions, patches and third-party
notices when distributing builds. Cite [van Kempen et al.](https://doi.org/10.1038/s41587-023-01773-0)
and the papers listed by the relevant module's help, plus each dataset used.
