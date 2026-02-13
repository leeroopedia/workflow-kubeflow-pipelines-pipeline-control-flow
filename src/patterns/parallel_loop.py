"""Parallel loop pipelines using dsl.ParallelFor.

Demonstrates fan-out execution over lists of items, including
dynamic lists from component outputs, structured parameter access,
static inline lists, and parallelism control.
"""

from kfp import dsl

from src.components.basic_ops import print_op
from src.components.data_ops import args_generator_op, concat_op, generate_structured_op


@dsl.pipeline(name="loop-dynamic-output")
def dynamic_loop_pipeline() -> None:
    """Pipeline that loops over dynamically generated items.

    A generator component produces a list of strings at runtime,
    and ParallelFor iterates over each item in parallel.
    """
    args_generator = args_generator_op()
    with dsl.ParallelFor(args_generator.output) as item:
        print_op(message=item)


@dsl.pipeline(name="loop-structured-params")
def structured_loop_pipeline(
    greeting: str = "this is a test for looping through parameters",
) -> None:
    """Pipeline that loops over structured items with named fields.

    A generator produces a list of dicts, and each iteration
    accesses individual fields (item.a, item.b) by name.

    Args:
        greeting: A greeting message printed before the loop.
    """
    print_op(message=greeting)

    generate_task = generate_structured_op()
    with dsl.ParallelFor(generate_task.output) as item:
        concat_task = concat_op(a=item.a, b=item.b)
        print_op(message=concat_task.output)


@dsl.pipeline(name="loop-static-items")
def static_loop_pipeline(
    greeting: str = "this is a test for looping through parameters",
) -> None:
    """Pipeline that loops over a statically defined list.

    Items are defined inline as JSON-encoded strings, and
    ParallelFor iterates over them without a generator component.

    Args:
        greeting: A greeting message printed before the loop.
    """
    import json

    print_op(message=greeting)
    static_loop_arguments = [
        json.dumps({"a": "1", "b": "2"}),
        json.dumps({"a": "10", "b": "20"}),
    ]

    with dsl.ParallelFor(static_loop_arguments) as item:
        concat_task = concat_op(a=item.a, b=item.b)
        print_op(message=concat_task.output)


@dsl.pipeline(name="loop-parallelism-control")
def parallelism_loop_pipeline() -> None:
    """Pipeline demonstrating parallelism control in loops.

    Uses the parallelism parameter to limit the maximum number
    of concurrent loop iterations to 10.
    """
    loop_args = [{"A_a": 1, "B_b": 2}, {"A_a": 10, "B_b": 20}]
    with dsl.ParallelFor(items=loop_args, parallelism=10) as item:
        print_op(message=item.A_a)
        print_op(message=item.B_b)
