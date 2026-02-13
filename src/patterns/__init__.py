"""KFP control flow pattern implementations.

Each module in this package demonstrates one control flow pattern:
- conditional: dsl.Condition for runtime branching
- parallel_loop: dsl.ParallelFor for fan-out iteration
- exit_handler: dsl.ExitHandler for guaranteed cleanup
- recursion: @dsl.graph_component for recursive sub-pipelines
"""

from src.patterns.conditional import (
    conditional_pipeline,
    nested_conditional_pipeline,
)
from src.patterns.parallel_loop import (
    dynamic_loop_pipeline,
    structured_loop_pipeline,
    static_loop_pipeline,
    parallelism_loop_pipeline,
)
from src.patterns.exit_handler import exit_handler_pipeline
from src.patterns.recursion import recursive_pipeline

__all__ = [
    "conditional_pipeline",
    "nested_conditional_pipeline",
    "dynamic_loop_pipeline",
    "structured_loop_pipeline",
    "static_loop_pipeline",
    "parallelism_loop_pipeline",
    "exit_handler_pipeline",
    "recursive_pipeline",
]
