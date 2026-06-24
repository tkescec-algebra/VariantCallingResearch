# Variant Calling Research

Research repository for gradually building and evaluating machine-learning approaches for germline variant calling from DNA sequencing data.

## Status

Phase 0A - repository bootstrap.

The project starts with human Genome in a Bottle HG002 data on GRCh38 before moving toward canine data. This keeps early development focused on a well-characterized benchmark with reference calls and high-confidence regions.

## Repository Layout

```text
docs/                 Project plan, decisions, experiment log, results register, references
configs/              Configuration files for planned and reproducible experiments
data/raw/             Raw input data kept out of Git
data/interim/         Intermediate data kept out of Git
data/processed/       Processed data kept out of Git
data/metadata/        Small metadata files that may be tracked
notebooks/            Exploration notebooks
src/                  Python package code
workflows/            Future workflow definitions
scripts/              Small command-line helper scripts
tests/                Automated tests
outputs/figures/      Small generated figures when appropriate
outputs/tables/       Small generated tables when appropriate
outputs/models/       Trained models kept out of Git
outputs/reports/      Generated reports
environment/          Environment setup notes and dependency files
```

Large genomic files, their indexes, generated datasets, and trained models must not be committed to Git.

## Next Step

Phase 0B: inspect a small GIAB HG002 example consisting of FASTA, BAM or CRAM, VCF, and BED data.
