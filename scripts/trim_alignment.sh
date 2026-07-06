#!/bin/bash
# Trim poorly-aligned columns from per-locus nucleotide alignments using trimAl.
#
# Dependency (not bundled): trimAl  https://github.com/inab/trimal
#
# Usage:
#   trim_alignment.sh --input-dir DIR --output-dir DIR [--trimal-bin PATH] [--gt FLOAT]
#
# Input:  DIR of *.fna alignment files (e.g. produced by codon_msa.sh).
# Output: OUTPUT_DIR/<locus>_gt<GT>.fasta, one trimmed alignment per locus.

set -euo pipefail

TRIMAL_BIN="trimal"
GT="0.85"

usage() {
    echo "Usage: $0 --input-dir DIR --output-dir DIR [--trimal-bin PATH] [--gt FLOAT]" >&2
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input-dir) INPUT_DIR="$2"; shift 2 ;;
        --output-dir) OUTPUT_DIR="$2"; shift 2 ;;
        --trimal-bin) TRIMAL_BIN="$2"; shift 2 ;;
        --gt) GT="$2"; shift 2 ;;
        -h|--help) usage ;;
        *) echo "Unknown argument: $1" >&2; usage ;;
    esac
done

: "${INPUT_DIR:?--input-dir is required}"
: "${OUTPUT_DIR:?--output-dir is required}"

mkdir -p "$OUTPUT_DIR"

for input_file in "$INPUT_DIR"/*.fna; do
    [ -e "$input_file" ] || continue
    base_name=$(basename "$input_file" .fna)
    output_file="${OUTPUT_DIR}/${base_name}_gt${GT}.fasta"

    if [ -f "$output_file" ]; then
        echo "Skipping ${base_name}, already processed."
        continue
    fi

    echo "Trimming ${base_name}..."
    "$TRIMAL_BIN" -in "$input_file" -out "$output_file" -gt "$GT"
done
