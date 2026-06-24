from pathlib import Path

import yaml

import src
import src.evaluation
import src.features
import src.io
import src.models
import src.pileup
import src.training
import src.visualization
from src.io.input_contracts import (
    AlignmentMetadata,
    HighConfidenceBedMetadata,
    ReferenceFastaMetadata,
    TruthVcfMetadata,
)


CONFIG_PATH = Path("configs/phase0b_hg002_micro_example.yaml")


def test_created_packages_import() -> None:
    assert src is not None
    assert src.io is not None
    assert src.features is not None
    assert src.pileup is not None
    assert src.models is not None
    assert src.training is not None
    assert src.evaluation is not None
    assert src.visualization is not None


def test_phase0b_config_has_required_keys() -> None:
    config = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))

    required_keys = {
        "experiment_id",
        "status",
        "sample_id",
        "reference_build",
        "initial_scope",
        "required_inputs",
        "target_variant_type",
        "intended_learning_goal",
        "seed",
    }

    assert required_keys <= set(config)
    assert config["experiment_id"] == "phase0b_hg002_micro_example"
    assert config["status"] == "planning"
    assert config["required_inputs"] == [
        "reference_fasta",
        "alignment_bam_or_cram",
        "truth_vcf",
        "high_confidence_bed",
    ]


def test_input_metadata_contracts_can_be_instantiated() -> None:
    reference = ReferenceFastaMetadata(
        path=Path("data/raw/reference.fasta"),
        reference_build="GRCh38",
        source_name="GIAB planning placeholder",
        index_path=Path("data/raw/reference.fasta.fai"),
    )
    alignment = AlignmentMetadata(
        path=Path("data/raw/hg002.cram"),
        sample_id="HG002",
        reference_build="GRCh38",
        file_format="CRAM",
        index_path=Path("data/raw/hg002.cram.crai"),
    )
    truth_vcf = TruthVcfMetadata(
        path=Path("data/raw/hg002.vcf.gz"),
        sample_id="HG002",
        reference_build="GRCh38",
        variant_scope="SNV",
        index_path=Path("data/raw/hg002.vcf.gz.tbi"),
    )
    high_confidence_bed = HighConfidenceBedMetadata(
        path=Path("data/raw/hg002_high_confidence.bed"),
        sample_id="HG002",
        reference_build="GRCh38",
        region_scope="very_small_interval_then_chr20_subset",
    )

    assert reference.reference_build == "GRCh38"
    assert alignment.sample_id == "HG002"
    assert truth_vcf.variant_scope == "SNV"
    assert high_confidence_bed.region_scope == "very_small_interval_then_chr20_subset"
