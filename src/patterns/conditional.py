"""Conditional branching pipelines using dsl.Condition.

Demonstrates how to gate task execution on runtime output values.
Includes basic single-level conditions and nested multi-level
decision trees.
"""

from kfp import dsl

from src.components.basic_ops import flip_coin_op, print_op


@dsl.pipeline(name="condition-basic")
def conditional_pipeline(
    text: str = "condition test",
    force_flip_result: str = "",
) -> None:
    """Pipeline with basic conditional branching.

    Flips a coin, then conditionally executes a second flip and
    print only when the first result is 'heads'.

    Args:
        text: A message to print inside the conditional branch.
        force_flip_result: If set, forces the coin flip result
            to this value instead of flipping randomly.
    """
    flip1 = flip_coin_op()
    print_op(message=flip1.output)

    with dsl.Condition(flip1.output == "heads"):
        flip2 = flip_coin_op()
        print_op(message=flip2.output)
        print_op(message=text)


@dsl.pipeline(name="nested-conditions")
def nested_conditional_pipeline() -> None:
    """Pipeline demonstrating nested conditional branches.

    Flips two coins, then uses nested dsl.Condition blocks to
    create a multi-level decision tree. The inner condition
    compares two runtime outputs against each other.
    """
    flip1 = flip_coin_op()
    print_op(message=flip1.output)
    flip2 = flip_coin_op()
    print_op(message=flip2.output)

    with dsl.Condition(flip1.output != "no-such-result"):  # always true
        flip3 = flip_coin_op()
        print_op(message=flip3.output)

        with dsl.Condition(flip2.output == flip3.output):
            flip4 = flip_coin_op()
            print_op(message=flip4.output)
