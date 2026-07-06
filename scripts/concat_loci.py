#!/usr/bin/env python3
"""Concatenate per-locus alignments into a single supermatrix, grouped by header.

Reads every FASTA/alignment file in a directory and concatenates, per header,
the sequences across all files (in filename order) into one output FASTA
record per header. This assumes each per-locus file already uses a consistent
header per species (see map_headers.py) -- if a --mapping-file is supplied,
headers are remapped on the fly before grouping instead of requiring a
separate pre-processing pass.

Usage:
    concat_loci.py --input-dir DIR --output FILE [--mapping-file FILE]
"""
import argparse
import os
from collections import defaultdict


def load_mapping(mapping_file):
    mapping = {}
    with open(mapping_file, "r") as f:
        for line in f:
            if line.strip():
                full_name, short_name = line.strip().split()
                mapping[short_name] = full_name
    return mapping


def resolve_header(raw_header, mapping, unmatched_headers):
    if mapping is None:
        return raw_header
    for short, full in mapping.items():
        if short in raw_header:
            return full
    unmatched_headers.append(raw_header)
    return raw_header


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input-dir", required=True, help="Directory of per-locus FASTA/alignment files")
    parser.add_argument("--output", required=True, help="Output concatenated FASTA file")
    parser.add_argument("--mapping-file", default=None,
                         help="Optional two-column file (full_name short_name) to remap headers before grouping")
    parser.add_argument("--extensions", nargs="+", default=[".fasta", ".fna", ".fa"],
                         help="File extensions to process (default: .fasta .fna .fa)")
    args = parser.parse_args()

    mapping = load_mapping(args.mapping_file) if args.mapping_file else None
    sequence_dict = defaultdict(list)
    unmatched_headers = []

    for filename in sorted(os.listdir(args.input_dir)):
        if not any(filename.endswith(ext) for ext in args.extensions):
            continue

        input_path = os.path.join(args.input_dir, filename)
        with open(input_path, "r") as fin:
            current_header = None
            current_seq = []

            def flush():
                if current_header is not None:
                    sequence_dict[current_header].append("".join(current_seq))

            for line in fin:
                line = line.replace("?", "N")
                if line.startswith(">"):
                    flush()
                    raw_header = line[1:].strip()
                    current_header = resolve_header(raw_header, mapping, unmatched_headers)
                    current_seq = []
                else:
                    current_seq.append(line.strip())
            flush()

    with open(args.output, "w") as fout:
        for header, seqs in sequence_dict.items():
            concatenated = "".join(seqs)
            fout.write(f">{header}\n{concatenated}\n")

    if unmatched_headers:
        print("\nUnmatched headers (no mapping found, kept as-is):")
        for uh in sorted(set(unmatched_headers)):
            print(uh)


if __name__ == "__main__":
    main()
