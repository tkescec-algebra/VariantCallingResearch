"""Typed metadata contracts for planned genomic inputs.

These contracts describe expected metadata only. They do not open, parse,
validate, or transform genomic files.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReferenceFastaMetadata:
    """Metadata describing a reference FASTA file."""

    path: Path
    reference_build: str
    source_name: str
    index_path: Path | None = None


@dataclass(frozen=True)
class AlignmentMetadata:
    """Metadata describing an indexed BAM or CRAM alignment file."""

    path: Path
    sample_id: str
    reference_build: str
    file_format: str
    index_path: Path | None = None


@dataclass(frozen=True)
class TruthVcfMetadata:
    """Metadata describing a truth VCF file."""

    path: Path
    sample_id: str
    reference_build: str
    variant_scope: str
    index_path: Path | None = None


@dataclass(frozen=True)
class HighConfidenceBedMetadata:
    """Metadata describing high-confidence regions in BED format."""

    path: Path
    sample_id: str
    reference_build: str
    region_scope: str
    index_path: Path | None = None
