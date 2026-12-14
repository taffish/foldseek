taf-foldseek 11-r1
Compare, cluster and view protein structures with Foldseek (CPU).

Usage:
  taf-foldseek [--help | --version]
  taf-foldseek [--compile] foldseek MODULE [ARGS...]
  taf-foldseek foldseek-resource {install,verify,list} [ARGS...]

Help and versions:
  -h, --help       Show this guide
  -v, --version    Show the package version
  --compile        Print generated shell without running the command
  --               End wrapper option parsing
  taf-foldseek -- -h
  taf-foldseek foldseek version
  taf-foldseek foldseek easy-search -h

Examples:
  taf-foldseek foldseek easy-search query.pdb target.pdb hits.tsv scratch --threads 1
  taf-foldseek foldseek easy-search query.pdb target.pdb report.html tmp-report --format-mode 3 --threads 1
  taf-foldseek foldseek createdb structures ref --threads 1
  taf-foldseek foldseek easy-search query.pdb ref matches.tsv tmp-db --threads 1
  taf-foldseek foldseek easy-cluster structures groups tmp-cluster --threads 1
  taf-foldseek foldseek easy-rbh queries structures pairs.tsv tmp-pairs --threads 1

Files and viewing:
  Keep inputs and outputs under the working directory. Use a fresh output and
  scratch path per run: results may be replaced and temporary files removed.
  Keep foldseek before the module. For spaces, pass the inner quotes too:
  taf-foldseek foldseek easy-search query.pdb "'target structures'" "'hits with spaces.tsv'" "'temp space'" --threads 1
  Use short identifiers without whitespace. Only run commands you trust.
  Open a trusted mode-3 HTML report locally. No server is needed.
  The report's Alignment panel uses WebGL. Save image downloads a PNG.

Terminal viewer (run in a real terminal after the first example; q quits):
  TAFFISH_CONTAINER_BACKEND=docker TAFFISH_DOCKER_RUN_ARGS="-t --env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
  TAFFISH_CONTAINER_BACKEND=podman TAFFISH_PODMAN_RUN_ARGS="-t --env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
  TAFFISH_CONTAINER_BACKEND=apptainer TAFFISH_APPTAINER_RUN_ARGS="--env TERM=xterm-256color" taf-foldseek foldseek structty query.pdb target.pdb hits.tsv
  No terminal? Use the HTML example instead. No ports or desktop are needed.

Optional resources:
  No download is required for structure-file comparisons.
  taf-foldseek foldseek databases -h
  taf-foldseek foldseek-resource install --help
  Set TAFFISH_FOLDSEEK_RESOURCE_PATH to a verified absolute host library root.
  TAFFISH_CONTAINER_BACKEND=docker taf-foldseek foldseek-resource list --resource-root /resources/foldseek
  TAFFISH_CONTAINER_BACKEND=podman taf-foldseek foldseek-resource list --resource-root /resources/foldseek
  TAFFISH_CONTAINER_BACKEND=apptainer taf-foldseek foldseek-resource list --resource-root /resources/foldseek
  The read-only mount does not choose a database. Pass the member path explicitly.
  Set TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT=0 for setup or to skip discovery.
  For setup use a writable bind, a pinned recipe and verified permissions.
  Use --source-dir for offline setup. --allow-download opts in to HTTPS.
  See README for recipes, recovery, mounts and separate resource licenses.

Use an AVX2 host on amd64 or native arm64. No GPU support.
