"""JCLR-CRE package exports."""

from src.jclr_cre.data_track_b import (
    EVAL_PROTOCOLS,
    TACRED_TEST_PROTOCOLS,
    GuardedTrackBStream,
    TrackBSample,
    build_seed_manifest,
    build_synthetic_track_b_stream,
    derive_seed,
    load_track_b_stream,
)
from src.jclr_cre.losses import LossOutput, RoutingClassifierAlignmentLoss, build_route_incidence_matrix
from src.jclr_cre.memory import StatisticalMemoryBank
from src.jclr_cre.metrics import JCLRMetricsTracker, compute_classification_calibration
from src.jclr_cre.model import JCLRConfig, JCLRModel, RepresentationExtractor
from src.jclr_cre.projection import FrozenProjection
from src.jclr_cre.sampler import ConditionalLatentSampler, LatentReplayBatch
from src.jclr_cre.statistics import JointClassStats, JointStatsEstimator, StreamingPairAccumulator
from src.jclr_cre.trainer import JCLRTrainer

__all__ = [
    "ConditionalLatentSampler",
    "EVAL_PROTOCOLS",
    "FrozenProjection",
    "GuardedTrackBStream",
    "JCLRConfig",
    "JCLRMetricsTracker",
    "JCLRModel",
    "JCLRTrainer",
    "JointClassStats",
    "JointStatsEstimator",
    "LatentReplayBatch",
    "LossOutput",
    "RepresentationExtractor",
    "RoutingClassifierAlignmentLoss",
    "StatisticalMemoryBank",
    "StreamingPairAccumulator",
    "TACRED_TEST_PROTOCOLS",
    "TrackBSample",
    "build_route_incidence_matrix",
    "build_seed_manifest",
    "build_synthetic_track_b_stream",
    "compute_classification_calibration",
    "derive_seed",
    "load_track_b_stream",
]
