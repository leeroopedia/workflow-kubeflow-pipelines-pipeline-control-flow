"""Data-oriented operations for parallel loop demonstrations.

These components generate and transform data used by the
ParallelFor control flow pattern examples.
"""

from typing import List

from kfp import dsl


@dsl.component
def args_generator_op() -> List[str]:
    """Generate a list of string arguments for dynamic loop iteration.

    Returns:
        List[str]: A list of string values to iterate over.
    """
    return ["1.1", "1.2", "1.3"]


@dsl.component
def concat_op(a: str, b: str) -> str:
    """Concatenate two strings and print the result.

    Args:
        a: First string.
        b: Second string.

    Returns:
        str: The concatenated result.
    """
    print(a + b)
    return a + b


@dsl.component
def generate_structured_op() -> list:
    """Generate a list of structured items (dicts) for loop iteration.

    Each item has keys 'a' and 'b' with integer values, useful
    for demonstrating structured parameter access in ParallelFor.

    Returns:
        list: A list of dicts with keys 'a' and 'b'.
    """
    return [{"a": i, "b": i * 10} for i in range(1, 5)]
