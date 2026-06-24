# Environment

Use Python 3.11 or newer in an isolated local environment. Either `venv` or Conda is suitable; choose the option that matches the machine where the project will run.

## venv Placeholder

```bash
python -m venv .venv
# activate the environment for your shell
python -m pip install --upgrade pip
python -m pip install -r environment/requirements-phase0.txt
```

## Conda Placeholder

```bash
conda create -n variant-calling-research python=3.11
conda activate variant-calling-research
python -m pip install -r environment/requirements-phase0.txt
```

Package categories needed for the early exploration work are: `pysam`, `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `jupyterlab`, `pytest`, `PyYAML`, `tqdm`, and `rich`.

Command-line genomics tools such as samtools, bcftools, bedtools, and an aligner will be introduced during the real input-data phase. They are not installed or configured in Phase 0A.
