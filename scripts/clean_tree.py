#!/usr/bin/env python3
"""Strip branch lengths (and any trailing numeric-suffix node labels) from a
Newick tree, leaving a topology-only tree.

Example:
    (A.1:1,B.1:1):8;   ->   (A,B);

Usage:
    clean_tree.py --input TREE.nwk --output CLEAN.nwk
    clean_tree.py < TREE.nwk > CLEAN.nwk
"""
import argparse
import re
import sys

# Matches a ".<suffix>:<branch length>" pair, or a bare ":<branch length>"
# immediately before a "," or ")".
BRANCH_LENGTH_PATTERN = re.compile(r'\.[^:,)\s]*:[0-9eE.\-]+|:[0-9eE.\-]+(?=[),])')


def clean_tree(newick):
    return BRANCH_LENGTH_PATTERN.sub('', newick)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--input', default=None, help="Input Newick file (default: stdin)")
    parser.add_argument('--output', default=None, help="Output Newick file (default: stdout)")
    args = parser.parse_args()

    infile = open(args.input) if args.input else sys.stdin
    newick = infile.read()
    if args.input:
        infile.close()

    cleaned = clean_tree(newick)

    outfile = open(args.output, 'w') if args.output else sys.stdout
    outfile.write(cleaned)
    if args.output:
        outfile.close()


if __name__ == '__main__':
    main()
