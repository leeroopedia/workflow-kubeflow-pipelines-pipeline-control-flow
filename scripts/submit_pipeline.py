#!/usr/bin/env python3
"""Submit a compiled pipeline to a running Kubeflow Pipelines instance.

Connects to a KFP deployment and creates a pipeline run from one
of the registered pipeline functions.

Usage:
    python scripts/submit_pipeline.py --pipeline combined_control_flow
    python scripts/submit_pipeline.py --pipeline condition_basic --host http://localhost:8080
    python scripts/submit_pipeline.py --list
    python scripts/submit_pipeline.py --help

Prerequisites:
    A running KFP deployment accessible via the --host endpoint.
    For local development, use: kubectl port-forward -n kubeflow svc/ml-pipeline-ui 8080:80
"""

import argparse
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import kfp

from src.patterns.conditional import conditional_pipeline, nested_conditional_pipeline
from src.patterns.parallel_loop import (
    dynamic_loop_pipeline,
    structured_loop_pipeline,
    static_loop_pipeline,
    parallelism_loop_pipeline,
)
from src.patterns.exit_handler import exit_handler_pipeline
from src.patterns.recursion import recursive_pipeline
from pipelines.combined_control_flow import combined_control_flow_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

PIPELINES = {
    "condition_basic": conditional_pipeline,
    "condition_nested": nested_conditional_pipeline,
    "loop_dynamic_output": dynamic_loop_pipeline,
    "loop_structured_params": structured_loop_pipeline,
    "loop_static_items": static_loop_pipeline,
    "loop_parallelism_control": parallelism_loop_pipeline,
    "exit_handler": exit_handler_pipeline,
    "recursive_loop": recursive_pipeline,
    "combined_control_flow": combined_control_flow_pipeline,
}


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--pipeline",
        choices=list(PIPELINES.keys()),
        help="Name of the pipeline to submit.",
    )
    parser.add_argument(
        "--host",
        default="http://localhost:8080",
        help="KFP API server endpoint (default: http://localhost:8080).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        dest="list_pipelines",
        help="List all available pipeline names and exit.",
    )
    parser.add_argument(
        "--wait",
        type=int,
        default=0,
        help="Seconds to wait for run completion (0 = don't wait).",
    )
    args = parser.parse_args()

    if args.list_pipelines:
        print("Available pipelines:")
        for name in PIPELINES:
            print(f"  - {name}")
        return

    if not args.pipeline:
        parser.error("--pipeline is required (use --list to see options)")

    pipeline_func = PIPELINES[args.pipeline]

    logger.info("Connecting to KFP at %s ...", args.host)
    client = kfp.Client(host=args.host)

    logger.info("Submitting pipeline: %s", args.pipeline)
    run = client.create_run_from_pipeline_func(
        pipeline_func=pipeline_func,
        arguments={},
    )
    logger.info("Run created: %s", run.run_id)

    if args.wait > 0:
        logger.info("Waiting up to %d seconds for completion...", args.wait)
        result = run.wait_for_run_completion(timeout=args.wait)
        logger.info("Run status: %s", result.run.status)
    else:
        logger.info("Run submitted. Check the KFP UI for progress.")


if __name__ == "__main__":
    main()
