"""Basic operations used across control flow pattern demonstrations.

These lightweight KFP components provide simple building blocks --
coin flips, random numbers, printing, and intentional failures --
that make it easy to observe control flow behavior at runtime.
"""

from kfp import dsl


@dsl.component
def flip_coin_op() -> str:
    """Flip a coin and output heads or tails randomly.

    Returns:
        str: Either "heads" or "tails", chosen at random.
    """
    import random
    result = random.choice(["heads", "tails"])
    print(result)
    return result


@dsl.component
def print_op(message: str):
    """Print a message to stdout.

    Args:
        message: The message to print.
    """
    print(message)


@dsl.component
def fail_op(message: str):
    """Print a message and then exit with a non-zero status.

    Useful for demonstrating exit handler behavior when a task fails.

    Args:
        message: The message to print before failing.
    """
    import sys
    print(message)
    sys.exit(1)


@dsl.component
def get_random_int_op(minimum: int, maximum: int) -> int:
    """Generate a random integer between minimum and maximum (inclusive).

    Args:
        minimum: Lower bound (inclusive).
        maximum: Upper bound (inclusive).

    Returns:
        int: A random integer in [minimum, maximum].
    """
    import random
    result = random.randint(minimum, maximum)
    print(result)
    return result
