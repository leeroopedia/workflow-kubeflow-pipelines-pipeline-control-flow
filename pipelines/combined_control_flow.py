"""Combined control flow pipeline.

Demonstrates how to compose multiple KFP control flow patterns --
exit handlers, parallel loops, and nested conditions -- in a single
pipeline for sophisticated orchestration.
"""

from kfp import dsl

from src.components.basic_ops import (
    flip_coin_op,
    get_random_int_op,
    print_op,
    fail_op,
)


@dsl.pipeline(
    name="tutorial-control-flows",
    description=(
        "Shows how to use dsl.Condition(), dsl.ParallelFor, "
        "and dsl.ExitHandler() together."
    ),
)
def combined_control_flow_pipeline() -> None:
    """Pipeline combining exit handlers, parallel loops, and nested conditions.

    1. An exit handler wraps a deliberate failure to show guaranteed cleanup.
    2. A coin is flipped.
    3. A ParallelFor iterates over ['heads', 'tails'].
    4. Inside each iteration, a Condition checks the flip result.
    5. A nested Condition further branches on a random number threshold.
    """
    # --- Exit Handler section ---
    exit_task = print_op(message="Exit handler has worked!")
    with dsl.ExitHandler(exit_task):
        fail_op(
            message="Failing the run to demonstrate that exit handler still gets executed."
        )

    # --- Parallel loop with nested conditions ---
    flip = flip_coin_op()

    with dsl.ParallelFor(["heads", "tails"]) as expected_result:
        with dsl.Condition(flip.output == expected_result):
            random_num = get_random_int_op(minimum=0, maximum=9)

            with dsl.Condition(random_num.output > 5):
                print_op(
                    message=f"{expected_result} and {random_num.output} > 5!"
                )
            with dsl.Condition(random_num.output <= 5):
                print_op(
                    message=f"{expected_result} and {random_num.output} <= 5!"
                )
