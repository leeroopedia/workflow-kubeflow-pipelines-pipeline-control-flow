"""Tests that all pipelines compile successfully to YAML.

These tests do not require a running KFP deployment -- they
only verify that the pipeline definitions are valid and can
be compiled to IR YAML without errors.
"""

import sys
import tempfile
from pathlib import Path

import pytest

# Ensure project root is importable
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


ALL_PIPELINES = [
    ("conditional_pipeline", conditional_pipeline),
    ("nested_conditional_pipeline", nested_conditional_pipeline),
    ("dynamic_loop_pipeline", dynamic_loop_pipeline),
    ("structured_loop_pipeline", structured_loop_pipeline),
    ("static_loop_pipeline", static_loop_pipeline),
    ("parallelism_loop_pipeline", parallelism_loop_pipeline),
    ("exit_handler_pipeline", exit_handler_pipeline),
    ("recursive_pipeline", recursive_pipeline),
    ("combined_control_flow_pipeline", combined_control_flow_pipeline),
]


@pytest.mark.parametrize("name,pipeline_func", ALL_PIPELINES)
def test_pipeline_compiles(name: str, pipeline_func) -> None:
    """Verify that each pipeline compiles to valid YAML without errors."""
    kfp_compiler = compiler.Compiler()
    with tempfile.NamedTemporaryFile(suffix=".yaml", delete=True) as tmp:
        kfp_compiler.compile(
            pipeline_func=pipeline_func,
            package_path=tmp.name,
        )
        content = Path(tmp.name).read_text()
        assert len(content) > 0, f"Compiled YAML for {name} is empty"
        assert "deploymentSpec" in content or "pipelineSpec" in content, (
            f"Compiled YAML for {name} does not contain expected KFP IR fields"
        )
