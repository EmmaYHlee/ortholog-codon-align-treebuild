#!/usr/bin/env python3
"""Convert an aligned FASTA file to (relaxed) PHYLIP format.

All sequences must already be the same length (i.e. aligned).

FASTA:
    >name1
    ATCTC
    >name2
    ATGTA

PHYLIP:
    2 5
    name1 ATCTC
    name2 ATGTA
"""
import argparse


def read_fasta(fp):
    name, seq = None, []
    for line in fp:
        line = line.rstrip()
        if line.startswith(">"):
            if name:
                yield name, ''.join(seq)
            name, seq = line[1:], []
        else:
            seq.append(line)
    if name:
        yield name, ''.join(seq)


def fasta_parser(fasta_file):
    names, seqs = [], []
    with open(fasta_file, 'r') as fp:
        for name, seq in read_fasta(fp):
            names.append(name)
            seqs.append(seq)
    return names, seqs


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('-i', '--input', required=True, help="Input alignment file in FASTA format")
    parser.add_argument('-o', '--output', required=True, help="Output alignment file in PHYLIP format")
    args = parser.parse_args()

    names, seqs = fasta_parser(args.input)
    assert len(names) == len(seqs)

    seq_lens = {len(seq) for seq in seqs}
    assert len(seq_lens) == 1, "All sequences must have the same length (is this an alignment?)"
    seq_len = seq_lens.pop()

    with open(args.output, 'w') as ali_file:
        ali_file.write(f"{len(seqs)} {seq_len}\n")
        ali_file.write("\n".join(f"{name} {seq}" for name, seq in zip(names, seqs)))


if __name__ == '__main__':
    main()
