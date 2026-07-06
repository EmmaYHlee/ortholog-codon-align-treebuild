#!/bin/bash
# Build codon-aware nucleotide multiple sequence alignments from a directory of
# per-locus coding-sequence FASTA files.
#
# Wraps three external tools in sequence, per locus:
#   1. hyphy pre-msa.bf   - frameshift-correct CDS and translate to protein
#   2. muscle -align      - align the translated protein sequences
#   3. hyphy post-msa.bf  - map the protein alignment back onto nucleotides
#
# Dependencies (not bundled, must be installed separately):
#   - HyPhy       https://github.com/veg/hyphy
#   - hyphy-analyses/codon-msa (pre-msa.bf / post-msa.bf)
#                 https://github.com/veg/hyphy-analyses
#   - MUSCLE      https://drive5.com/muscle
#
# Usage:
#   codon_msa.sh --input-dir DIR --output-dir DIR --intermediate-dir DIR \
#                --hyphy-scripts-dir DIR [--muscle-bin PATH] [--hyphy-bin PATH] [--jobs N]
#
# Input:  DIR of *.fa / *.fasta files, one per locus, each containing
#         unaligned coding-sequence (nucleotide) records for multiple species.
#         At least one sequence per file must be in frame.
# Output: OUTPUT_DIR/<locus>_msa.fna, one in-frame nucleotide MSA per locus.

set -euo pipefail

MUSCLE_BIN="muscle"
HYPHY_BIN="hyphy"
JOBS=4

usage() {
    echo "Usage: $0 --input-dir DIR --output-dir DIR --intermediate-dir DIR --hyphy-scripts-dir DIR [--muscle-bin PATH] [--hyphy-bin PATH] [--jobs N]" >&2
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --input-dir) INPUT_DIR="$2"; shift 2 ;;
        --output-dir) OUTPUT_DIR="$2"; shift 2 ;;
        --intermediate-dir) INTERMEDIATE_DIR="$2"; shift 2 ;;
        --hyphy-scripts-dir) HYPHY_SCRIPTS_DIR="$2"; shift 2 ;;
        --muscle-bin) MUSCLE_BIN="$2"; shift 2 ;;
        --hyphy-bin) HYPHY_BIN="$2"; shift 2 ;;
        --jobs) JOBS="$2"; shift 2 ;;
        -h|--help) usage ;;
        *) echo "Unknown argument: $1" >&2; usage ;;
    esac
done

: "${INPUT_DIR:?--input-dir is required}"
: "${OUTPUT_DIR:?--output-dir is required}"
: "${INTERMEDIATE_DIR:?--intermediate-dir is required}"
: "${HYPHY_SCRIPTS_DIR:?--hyphy-scripts-dir is required}"

mkdir -p "$OUTPUT_DIR" "$INTERMEDIATE_DIR"

process_file() {
    input_file="$1"
    base_name=$(basename "$input_file")
    base_name="${base_name%.*}"
    output_file="${OUTPUT_DIR}/${base_name}_msa.fna"

    if [ -f "$output_file" ]; then
        echo "Skipping ${base_name}, already processed."
        return
    fi

    echo "Processing ${base_name}..."

    "$HYPHY_BIN" "${HYPHY_SCRIPTS_DIR}/pre-msa.bf" \
        --input "$input_file" \
        --rna "${INTERMEDIATE_DIR}/${base_name}.fna" \
        --protein "${INTERMEDIATE_DIR}/${base_name}.faa"

    "$MUSCLE_BIN" -align "${INTERMEDIATE_DIR}/${base_name}.faa" \
            -output "${INTERMEDIATE_DIR}/${base_name}_muscle.faa"

    "$HYPHY_BIN" "${HYPHY_SCRIPTS_DIR}/post-msa.bf" \
        --protein-msa "${INTERMEDIATE_DIR}/${base_name}_muscle.faa" \
        --nucleotide-sequences "${INTERMEDIATE_DIR}/${base_name}.fna" \
        --output "$output_file" \
        --compress No
}

export -f process_file
export MUSCLE_BIN HYPHY_BIN OUTPUT_DIR INTERMEDIATE_DIR HYPHY_SCRIPTS_DIR

find "$INPUT_DIR" -maxdepth 1 \( -name "*.fa" -o -name "*.fasta" \) | \
    xargs -P "$JOBS" -n 1 -I {} bash -c 'process_file "$@"' _ {}
