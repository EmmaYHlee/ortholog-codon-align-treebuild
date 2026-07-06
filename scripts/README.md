# ortholog-codon-align-treebuild

Pipeline for turning single-copy ortholog coding sequences into a codon-aware
multiple sequence alignment and a species tree.

## What it does

Given one FASTA file per ortholog gene family (each containing unaligned
coding sequences from multiple species), the pipeline:

1. **Codon-aware alignment** (`scripts/codon_msa.sh`) — corrects frameshifts,
   translates to protein, aligns the protein sequences, and maps the
   alignment back onto nucleotides.
2. **Alignment trimming** (`scripts/trim_alignment.sh`) — removes poorly
   aligned columns.
3. **Header remapping** (`scripts/map_headers.py`) — maps short per-sequence
   IDs to full species names using a two-column mapping file.
4. **Concatenation** (`scripts/concat_loci.py`) — concatenates the per-locus
   alignments into a single supermatrix, grouped by species.
5. **Format conversion** (`scripts/fasta_to_phylip.py`) — converts the
   supermatrix to PHYLIP.
6. **Species tree inference** (`scripts/build_species_tree.sh`) — runs
   [CASTER-site](https://github.com/chaoszhang/CASTER) directly on the
   supermatrix (a site-based coalescent method, so no per-locus gene trees
   are required).
7. **Tree cleanup** (`scripts/clean_tree.py`) — optionally strips branch
   lengths/support labels down to a topology-only tree.

Each script is a standalone CLI tool with no hardcoded paths, so any stage
can be run independently or slotted into a different workflow.

## Dependencies

None of these tools are bundled in this repo — install them separately and
point the scripts at their binaries:

| Tool | Used for | Link |
|---|---|---|
| HyPhy | frameshift correction / codon mapping | https://github.com/veg/hyphy |
| hyphy-analyses `codon-msa` scripts (`pre-msa.bf`, `post-msa.bf`) | codon-aware alignment | https://github.com/veg/hyphy-analyses |
| MUSCLE (v5) | protein alignment | https://drive5.com/muscle |
| trimAl | alignment trimming | https://github.com/inab/trimal |
| CASTER | species tree inference | https://github.com/chaoszhang/CASTER |

## Usage

```bash
S=scripts

$S/codon_msa.sh \
  --input-dir  example/input \
  --output-dir example/expected_output/aligned_msa \
  --intermediate-dir /tmp/codon_msa_work \
  --hyphy-scripts-dir /path/to/hyphy-analyses/codon-msa \
  --muscle-bin /path/to/muscle

$S/trim_alignment.sh \
  --input-dir  example/expected_output/aligned_msa \
  --output-dir example/expected_output/trimmed \
  --trimal-bin /path/to/trimal \
  --gt 0.85

python3 $S/map_headers.py \
  --mapping-file species_mapping.txt \
  --input-dir  example/expected_output/trimmed \
  --output-dir example/expected_output/mapped

python3 $S/concat_loci.py \
  --input-dir example/expected_output/mapped \
  --output    example/expected_output/supermatrix.fasta

python3 $S/fasta_to_phylip.py \
  --input  example/expected_output/supermatrix.fasta \
  --output example/expected_output/supermatrix.phy

$S/build_species_tree.sh \
  --input  example/expected_output/supermatrix.phy \
  --output example/expected_output/species_tree.nwk \
  --caster-bin /path/to/caster-site

# optional: strip branch lengths/labels down to bare topology
python3 $S/clean_tree.py \
  --input  example/expected_output/species_tree.nwk \
  --output example/expected_output/species_tree.clean.nwk
```

The `species_mapping.txt` file used in the header-remapping step is a
whitespace-separated two-column file: `full_species_name short_id`.

## Example

`example/input/` contains five real single-copy ortholog gene families
(66 bird species each) pulled from an avian phylogenomics dataset, small
enough to run the full pipeline through in a few minutes on a laptop.

`example/expected_output/` contains the output of running steps 1–5 above
on that input: per-locus codon-aware alignments, trimmed alignments,
species-remapped alignments, and the final 66-species, 2857bp concatenated
supermatrix (`supermatrix.fasta` / `supermatrix.phy`). Species-tree inference
(step 6) requires a CASTER build matching your system's C++ runtime and is
left to the user to run against `supermatrix.phy`.
