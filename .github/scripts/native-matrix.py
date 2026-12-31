#!/usr/bin/env python3
"""Generate the native (Rust) agent build matrix filtered to target platforms.

This is the single source of truth for the `strategy.matrix.include` arrays of
the Rust native driver jobs in agents-release.yml. Keeping the matrix data here
instead of inline in the workflow avoids duplicating the platform list between
the workflow and the release-time platform resolver, so a target-platform
subset (for example `windows-x64`) prunes the matrix without touching the job
definitions.
"""

import argparse
import json

ALL_PLATFORMS = [
    "macos-aarch64",
    "macos-x64",
    "linux-aarch64",
    "linux-x64",
    "windows-aarch64",
    "windows-x64",
]

_DUCKDB_PLATFORMS = [
    {"runner": "macos-latest", "target": "aarch64-apple-darwin", "platform": "macos-aarch64", "extension": ""},
    {"runner": "macos-15-intel", "target": "x86_64-apple-darwin", "platform": "macos-x64", "extension": ""},
    {
        "runner": "ubuntu-22.04-arm",
        "target": "aarch64-unknown-linux-gnu",
        "platform": "linux-aarch64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_aarch64",
    },
    {
        "runner": "ubuntu-22.04",
        "target": "x86_64-unknown-linux-gnu",
        "platform": "linux-x64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_x86_64",
    },
    {"runner": "windows-2022", "target": "aarch64-pc-windows-msvc", "platform": "windows-aarch64", "extension": ".exe"},
    {"runner": "windows-2022", "target": "x86_64-win7-windows-msvc", "platform": "windows-x64", "extension": ".exe", "win7": True},
]

# duckdb is the default engine (1.5.6); duckdb-2 ships DuckDB 2.0.1 for opt-in
# use. Both variants are built for every targeted platform.
DUCKDB = [
    {**row, "variant": variant}
    for variant in ("duckdb", "duckdb-2")
    for row in _DUCKDB_PLATFORMS
]

SQLITE_WORKER = [
    {
        "runner": "ubuntu-22.04",
        "target": "x86_64-unknown-linux-musl",
        "platform": "linux-x64",
        "rustflags": "-C target-feature=+crt-static",
    },
    {
        "runner": "ubuntu-22.04-arm",
        "target": "aarch64-unknown-linux-musl",
        "platform": "linux-aarch64",
        "rustflags": "-C target-feature=+crt-static -C link-arg=-z -C link-arg=max-page-size=65536",
    },
]

TDENGINE = [
    {"runner": "macos-latest", "target": "aarch64-apple-darwin", "platform": "macos-aarch64", "extension": "", "smoke": True},
    {"runner": "macos-15-intel", "target": "x86_64-apple-darwin", "platform": "macos-x64", "extension": "", "smoke": True},
    {
        "runner": "ubuntu-22.04-arm",
        "target": "aarch64-unknown-linux-gnu",
        "platform": "linux-aarch64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_aarch64",
    },
    {
        "runner": "ubuntu-22.04",
        "target": "x86_64-unknown-linux-gnu",
        "platform": "linux-x64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_x86_64",
    },
    {"runner": "windows-2022", "target": "aarch64-pc-windows-msvc", "platform": "windows-aarch64", "extension": ".exe"},
    {"runner": "windows-2022", "target": "x86_64-win7-windows-msvc", "platform": "windows-x64", "extension": ".exe", "smoke": True, "win7": True},
]

CNOSDB = [
    {"runner": "macos-latest", "target": "aarch64-apple-darwin", "platform": "macos-aarch64", "extension": "", "smoke": True},
    {"runner": "macos-15-intel", "target": "x86_64-apple-darwin", "platform": "macos-x64", "extension": "", "smoke": True},
    {
        "runner": "ubuntu-22.04-arm",
        "target": "aarch64-unknown-linux-gnu",
        "platform": "linux-aarch64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_aarch64",
    },
    {
        "runner": "ubuntu-22.04",
        "target": "x86_64-unknown-linux-gnu",
        "platform": "linux-x64",
        "extension": "",
        "manylinux_image": "quay.io/pypa/manylinux_2_28_x86_64",
    },
    {"runner": "windows-2022", "target": "aarch64-pc-windows-msvc", "platform": "windows-aarch64", "extension": ".exe"},
    {"runner": "windows-2022", "target": "x86_64-win7-windows-msvc", "platform": "windows-x64", "extension": ".exe", "smoke": True, "win7": True},
]

MATRICES = {
    "duckdb": DUCKDB,
    "sqlite-worker": SQLITE_WORKER,
    "tdengine": TDENGINE,
    "cnosdb": CNOSDB,
}

# The SQLite SSH worker executes on the remote SSH host, so its Linux binaries
# must ship in every bundle regardless of the desktop target platform (#8987).
FORCE_PLATFORMS = {"sqlite-worker": ["linux-x64", "linux-aarch64"]}


def build_matrix(job_name, platforms):
    source = MATRICES[job_name]
    wanted = set(platforms) | set(FORCE_PLATFORMS.get(job_name, []))
    return [row for row in source if row["platform"] in wanted]


def main():
    parser = argparse.ArgumentParser(description="Filter a native build matrix to target platforms.")
    parser.add_argument("job", choices=sorted(MATRICES))
    parser.add_argument("platforms", nargs="*", default=ALL_PLATFORMS)
    args = parser.parse_args()
    platforms = args.platforms or ALL_PLATFORMS
    for platform in platforms:
        if platform not in ALL_PLATFORMS:
            parser.error(f"unknown platform: {platform}")
    print(json.dumps(build_matrix(args.job, platforms)))


if __name__ == "__main__":
    main()
