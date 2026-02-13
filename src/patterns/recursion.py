"""Recursive sub-pipeline using @dsl.graph_component.

Demonstrates how to create a pipeline that calls itself recursively,
using dsl.Condition to gate the recursive call and prevent infinite
loops. Caching is disabled to ensure each iteration produces a fresh
result.
"""

from kfp import dsl

from src.components.basic_ops import flip_coin_op, print_op


@dsl.graph_component
def flip_component(flip_result: str) -> None:
    """Recursive graph component that flips coins until tails.

    Prints the current result, flips again, and calls itself
    recursively if the new flip is 'heads'. Terminates when
    the flip is 'tails'.

    Args:
        flip_result: The result from the previous coin flip.
    """
    print_flip = print_op(message=flip_result)
    flip_again = flip_coin_op().after(print_flip)
    # Disable caching to prevent infinite loops from cached results
    flip_again.execution_options.caching_strategy.max_cache_staleness = "P0D"

    with dsl.Condition(flip_again.output == "heads"):
        flip_component(flip_again.output)


@dsl.pipeline(
    name="recursive-loop-pipeline",
    description="Shows how to create recursive loops using graph_component.",
)
def recursive_pipeline() -> None:
    """Pipeline with recursive coin-flip loop.

    Performs an initial coin flip, then enters a recursive
    graph component that keeps flipping until 'tails' appears.
    Prints a completion message when the recursion ends.
    """
    first_flip = flip_coin_op()
    first_flip.execution_options.caching_strategy.max_cache_staleness = "P0D"

    flip_loop = flip_component(first_flip.output)
    print_op(message="cool, it is over.").after(flip_loop)
