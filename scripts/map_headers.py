#!/usr/bin/env python3
"""Remap short per-sequence FASTA headers to full species names.

Each file in the input directory is a per-locus FASTA/alignment. Headers are
matched against a two-column mapping file (full_name<whitespace>short_name)
by substring search, so headers can carry extra specimen/accession suffixes
around the short code. Also replaces "?" gap characters with "N".

Usage:
    map_headers.py --mapping-file FILE --input-dir DIR --output-dir DIR
"""
import argparse
import os


def load_mapping(mapping_file):
    mapping = {}
    with open(mapping_file, "r") as f:
        for line in f:
            if line.strip():
                full_name, short_name = line.strip().split()
                mapping[short_name] = full_name
    return mapping


def remap_file(input_path, output_path, mapping, unmatched_headers):
    with open(input_path, "r") as fin, open(output_path, "w") as fout:
        current_header = None
        current_seq = []

        def flush():
            if current_header is not None:
                fout.write(f">{current_header}\n{''.join(current_seq)}\n")

        for line in fin:
            line = line.replace("?", "N")
            if line.startswith(">"):
                flush()
                raw_header = line[1:].strip()
                matched = False
                for short, full in mapping.items():
                    if short in raw_header:
                        current_header = full
                        matched = True
                        break
                if not matched:
                    current_header = raw_header
                    unmatched_headers.append(raw_header)
                current_seq = []
            else:
                current_seq.append(line.strip())
        flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mapping-file", required=True, help="Two-column file: full_name short_name")
    parser.add_argument("--input-dir", required=True, help="Directory of per-locus FASTA/alignment files")
    parser.add_argument("--output-dir", required=True, help="Directory to write remapped files to")
    parser.add_argument("--extensions", nargs="+", default=[".fasta", ".fna"],
                         help="File extensions to process (default: .fasta .fna)")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    mapping = load_mapping(args.mapping_file)
    unmatched_headers = []

    for filename in sorted(os.listdir(args.input_dir)):
        if not any(filename.endswith(ext) for ext in args.extensions):
            continue
        remap_file(
            os.path.join(args.input_dir, filename),
            os.path.join(args.output_dir, filename),
            mapping,
            unmatched_headers,
        )

    if unmatched_headers:
        print("\nUnmatched headers (no mapping found):")
        for uh in sorted(set(unmatched_headers)):
            print(uh)


if __name__ == "__main__":
    main()
