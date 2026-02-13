"""Exit handler pipeline using dsl.ExitHandler.

Demonstrates how to guarantee that a cleanup or notification task
runs after a section of the pipeline completes, regardless of
whether the enclosed tasks succeeded or failed.
"""

from kfp import dsl

from src.components.basic_ops import print_op, fail_op


@dsl.pipeline(name="pipeline-with-exit-handler")
def exit_handler_pipeline(message: str = "Hello World!") -> None:
    """Pipeline with an exit handler for guaranteed cleanup.

    Defines an exit task that always runs after the main body.
    The main body includes a print and an intentional failure to
    demonstrate that the exit handler executes regardless.

    Args:
        message: A message to print in the main pipeline body.
    """
    exit_task = print_op(message="Exit handler has worked!")

    with dsl.ExitHandler(exit_task):
        print_op(message=message)
        fail_op(message="Task failed.")
