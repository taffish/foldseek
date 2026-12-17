taf-foldseek 11-r2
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

Database search and export:
  Use the ref prefix from createdb above. Keep all companion files together.
  taf-foldseek foldseek createdb queries inputdb --threads 1
  taf-foldseek foldseek search inputdb ref matches tmp-search --threads 1
  taf-foldseek foldseek convertalis inputdb ref matches converted.tsv --threads 1
  taf-foldseek foldseek convert2pdb ref copy.pdb --threads 1
  taf-foldseek foldseek convert2pdb ref copy.cif --pdb-output-format 1 --threads 1
  Use the same databases in the same order when converting search results.

Complexes and interfaces:
  Use multi-chain PDB files. Interfaces need chains in contact.
  taf-foldseek foldseek easy-multimersearch left.pdb right.pdb multimer.tsv tmp-multimer --threads 1
  taf-foldseek foldseek easy-interfacesearch left.pdb right.pdb interface.tsv tmp-interface --threads 1
  taf-foldseek foldseek easy-multimercluster complexes multigroups tmp-multimercluster --threads 1
  taf-foldseek foldseek easy-interfacecluster complexes contacts tmp-interfacecluster --threads 1
  Searches also write a summary with _report appended to the output name.
  Clustering writes <prefix>_cluster.tsv and <prefix>_rep_seq.fasta.
  Only easy-cluster also writes <prefix>_all_seqs.fasta in these examples.

Files and viewing:
  Keep inputs and outputs under the working directory. Use a fresh output and
  scratch path per run: results may be replaced and temporary files removed.
  Keep foldseek before the module. For spaces, pass the inner quotes too:
  taf-foldseek foldseek easy-search query.pdb "'target structures'" "'hits with spaces.tsv'" "'temp space'" --threads 1
  Use short identifiers without whitespace. Only run commands you trust.
  Open a trusted mode-3 HTML report locally. No server is needed.
  The report's Alignment panel uses WebGL. Save image downloads a PNG.
  To export aligned coordinates instead, use a fresh prefix for mode 5:
  taf-foldseek foldseek easy-search query.pdb target.pdb super tmp-super --format-mode 5 --threads 1
  Inspect the derived PDB files. The base file itself can be empty.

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
  taf-foldseek foldseek-resource verify --resource-root /resources/foldseek --id local--1
  taf-foldseek foldseek easy-search query.pdb /resources/foldseek/local--1/ref shared.tsv tmp-shared --threads 1
  Set TAFFISH_FOLDSEEK_RESOURCE_AUTO_MOUNT=0 for setup or to skip discovery.
  For setup use a writable bind, a pinned recipe and verified permissions.
  Use --source-dir for offline setup. --allow-download opts in to HTTPS.
  This release reads 11-r1 members. Keep a separate library for older clients.
  See README for recipes, recovery, mounts and separate resource licenses.

Use an AVX2 host on amd64 or native arm64. No GPU support.
