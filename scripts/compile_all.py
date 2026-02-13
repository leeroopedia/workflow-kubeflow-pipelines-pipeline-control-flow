#!/usr/bin/env python3
"""Compile all control flow pipelines to KFP IR YAML.

Compiles each pattern pipeline and the combined pipeline into
YAML files that can be uploaded to a Kubeflow Pipelines deployment.

Usage:
    python scripts/compile_all.py
    python scripts/compile_all.py --output-dir ./compiled
    python scripts/compile_all.py --pattern conditional
    python scripts/compile_all.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from kfp import compiler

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

# Registry of all compilable pipelines grouped by pattern
PIPELINE_REGISTRY = {
    "conditional": {
        "condition_basic": conditional_pipeline,
        "condition_nested": nested_conditional_pipeline,
    },
    "parallel_loop": {
        "loop_dynamic_output": dynamic_loop_pipeline,
        "loop_structured_params": structured_loop_pipeline,
        "loop_static_items": static_loop_pipeline,
        "loop_parallelism_control": parallelism_loop_pipeline,
    },
    "exit_handler": {
        "exit_handler": exit_handler_pipeline,
    },
    "recursion": {
        "recursive_loop": recursive_pipeline,
    },
    "combined": {
        "combined_control_flow": combined_control_flow_pipeline,
    },
}


def compile_pipelines(output_dir: Path, pattern: str = "all") -> None:
    """Compile selected pipelines to YAML.

    Args:
        output_dir: Directory to write compiled YAML files.
        pattern: Pattern group to compile, or "all" for everything.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    kfp_compiler = compiler.Compiler()

    groups = PIPELINE_REGISTRY if pattern == "all" else {pattern: PIPELINE_REGISTRY[pattern]}
    compiled_count = 0

    for group_name, pipelines in groups.items():
        for pipeline_name, pipeline_func in pipelines.items():
            output_path = output_dir / f"{pipeline_name}.yaml"
            logger.info("Compiling %s/%s -> %s", group_name, pipeline_name, output_path)
            kfp_compiler.compile(
                pipeline_func=pipeline_func,
                package_path=str(output_path),
            )
            compiled_count += 1

    logger.info("Compiled %d pipeline(s) to %s", compiled_count, output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "compiled",
        help="Directory to write compiled YAML files (default: ./compiled)",
    )
    parser.add_argument(
        "--pattern",
        choices=["all", "conditional", "parallel_loop", "exit_handler", "recursion", "combined"],
        default="all",
        help="Which pattern group to compile (default: all)",
    )
    args = parser.parse_args()

    logger.info("Starting pipeline compilation...")
    compile_pipelines(output_dir=args.output_dir, pattern=args.pattern)
    logger.info("Done.")


if __name__ == "__main__":
    main()
