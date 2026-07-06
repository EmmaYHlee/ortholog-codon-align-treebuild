#!/bin/bash
# Infer a species tree directly from a concatenated PHYLIP supermatrix using
# CASTER-site (a site-based coalescent method -- no per-locus gene trees
# needed as input).
#
# Dependency (not bundled): CASTER  https://github.com/chaoszhang/CASTER
#
# Usage:
#   build_species_tree.sh --input SUPERMATRIX.phy --output TREE.nwk [--caster-bin PATH]

set -euo pipefail

CASTER_BIN="caster-site"

usage() {
    echo "Usage: $0 --input SUPERMATRIX.phy --output TREE.nwk [--caster-bin PATH]" >&2
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input) INPUT="$2"; shift 2 ;;
        --output) OUTPUT="$2"; shift 2 ;;
        --caster-bin) CASTER_BIN="$2"; shift 2 ;;
        -h|--help) usage ;;
        *) echo "Unknown argument: $1" >&2; usage ;;
    esac
done

: "${INPUT:?--input is required}"
: "${OUTPUT:?--output is required}"

mkdir -p "$(dirname "$OUTPUT")"
"$CASTER_BIN" -o "$OUTPUT" -f phylip "$INPUT"
