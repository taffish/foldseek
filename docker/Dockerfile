# GitHub Actions builds from the repository root. The Alpine branch packages
# can change; record the resolved build and runtime package sets separately.
# Compare both inventories on rebuild and repeat native tests after any drift.
FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf AS build
ARG TARGETARCH
ARG BUILD_JOBS=2
WORKDIR /build
RUN apk add --no-cache build-base cmake ninja cargo rust zlib-dev bzip2-dev curl ca-certificates patch xxd
# Codeload may regenerate archives. Verify the pinned commit and investigate
# a digest mismatch before updating the source lock in a new package.
RUN curl --retry 5 --retry-all-errors -fsSL \
    https://codeload.github.com/steineggerlab/foldseek/tar.gz/b853a934220a12e4a1815dbc7640b88dc9f17c75 -o source.tar.gz \
 && echo '24ccb4e64a36f36d127d35662a968392dc47219ce5bec04fe833735e6a9f39dd  source.tar.gz' | sha256sum -c - \
 && mkdir source && tar -xzf source.tar.gz --strip-components=1 -C source
COPY docker/patches/html-labels.patch /build/
RUN cd source && patch --batch --fuzz=0 -p1 < ../html-labels.patch
RUN --network=none set -eu; \
    case "$TARGETARCH" in amd64) simd=AVX2;; arm64) simd=ARM8;; *) exit 64;; esac; \
    export CARGO_NET_OFFLINE=true; \
    cmake -S source -B obj -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
       -DVERSION_OVERRIDE=b853a934220a12e4a1815dbc7640b88dc9f17c75 -DNATIVE_ARCH=0 "-DHAVE_$simd=1" \
       -DHAVE_TESTS=0 -DHAVE_MPI=0 -DENABLE_CUDA=0 -DENABLE_STRUCTTY=1 -DENABLE_PROSTT5=1; \
    cmake --build obj --target foldseek --parallel "$BUILD_JOBS"; \
    mkdir -p /out/bin /out/notices; \
    cp obj/src/foldseek /out/bin/foldseek; strip /out/bin/foldseek; \
    cp source/LICENSE.md source/README.md html-labels.patch /out/; \
    apk info -vv > /out/build-packages.txt; \
    find source/lib -type f \( -iname '*license*' -o -iname '*copying*' -o -iname 'notice*' \) > notices; \
    while read -r f; do mkdir -p "/out/notices/$(dirname "$f")"; cp "$f" "/out/notices/$f"; done < notices

FROM alpine:3.24.4@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
RUN apk add --no-cache bash ca-certificates curl gawk grep gzip tar coreutils python3 libstdc++ libgomp libatomic zlib libbz2
ENV FOLDSEEK_HOME=/opt/foldseek TAFFISH_ENV=TAFFISH TAFFISH_NAME=foldseek PYTHONDONTWRITEBYTECODE=1
COPY --from=build /out/ /opt/foldseek/
COPY --chmod=0755 docker/foldseek /usr/local/bin/foldseek
COPY --chmod=0755 docker/foldseek-resource.py /usr/local/bin/foldseek-resource
COPY --chmod=0644 src/foldseek_validation.py docker/foldseek_transaction.py /usr/local/bin/
COPY --chmod=0644 docker/smoke.py /opt/foldseek/
WORKDIR /tmp
# Read the installed package database without downloading repository indexes.
RUN --network=none apk --repositories-file /dev/null --no-cache info -vv > /opt/foldseek/runtime-packages.txt \
 && foldseek version > /tmp/foldseek-id \
 && test "$(cat /tmp/foldseek-id)" = 'b853a934220a12e4a1815dbc7640b88dc9f17c75' \
 && rm /tmp/foldseek-id \
 && foldseek-resource --help >/dev/null
