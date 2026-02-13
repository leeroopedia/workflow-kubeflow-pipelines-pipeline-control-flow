# KFP Pipeline Control Flow Patterns

> Ready-to-use examples of conditional branching, parallel loops, exit handlers, and recursive sub-pipelines in Kubeflow Pipelines.

## Overview

### What is this?

A collection of Kubeflow Pipelines (KFP) examples that demonstrate how to build non-linear, production-grade ML pipelines. Instead of running tasks one after another, these patterns let your pipeline make runtime decisions, process data in parallel, handle failures gracefully, and iterate until a condition is met.

### Why use this?

Sequential pipelines are straightforward but limiting. Real-world ML workloads need to:
- Skip expensive steps when data quality checks fail
- Fan out hyperparameter searches across many configurations
- Clean up cloud resources even when a training run crashes
- Retrain models in a loop until accuracy targets are reached

Without these patterns, you'd have to build custom orchestration logic outside of KFP or split your pipeline into multiple disconnected runs.

### When to use this?

Use these patterns when your pipeline needs any of the following:

- **Runtime branching** -- execute different paths based on intermediate results
- **Parallel fan-out** -- process a variable-length list of items concurrently
- **Guaranteed cleanup** -- release resources or send notifications regardless of success/failure
- **Iterative loops** -- repeat a sequence until a quality metric is satisfied

**Example use cases:**
- Run model evaluation only if training loss is below a threshold
- Sweep hyperparameters in parallel with controlled concurrency
- Ensure GPU instances are released even when training fails
- Retrain a model incrementally until MSE drops below a target

---

## Quick Start

### Prerequisites

- Python 3.10+
- A Kubeflow Pipelines deployment (for submission; not required for compilation)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-kubeflow-pipelines-pipeline-control-flow.git
cd workflow-kubeflow-pipelines-pipeline-control-flow
pip install -r requirements.txt
```

### Basic Usage

```bash
# Compile all pipelines to YAML
python scripts/compile_all.py

# Compile only one pattern group
python scripts/compile_all.py --pattern conditional

# Submit a pipeline to a running KFP instance
python scripts/submit_pipeline.py --pipeline combined_control_flow --host http://localhost:8080

# List all available pipelines
python scripts/submit_pipeline.py --list
```

---

## Project Structure

```
workflow-kubeflow-pipelines-pipeline-control-flow/
├── README.md
├── requirements.txt
├── config/
│   └── default.yaml               # Default configuration values
├── src/
│   ├── __init__.py
│   ├── components/                 # Reusable lightweight KFP components
│   │   ├── __init__.py
│   │   ├── basic_ops.py           # flip_coin, print, fail, random_int
│   │   └── data_ops.py           # args_generator, concat, structured data
│   └── patterns/                   # One module per control flow pattern
│       ├── __init__.py
│       ├── conditional.py         # dsl.Condition examples
│       ├── parallel_loop.py       # dsl.ParallelFor examples
│       ├── exit_handler.py        # dsl.ExitHandler example
│       └── recursion.py           # @dsl.graph_component example
├── pipelines/
│   ├── __init__.py
│   └── combined_control_flow.py   # All patterns composed together
├── scripts/
│   ├── compile_all.py             # Compile pipelines to IR YAML
│   └── submit_pipeline.py         # Submit a pipeline to KFP
├── tests/
│   ├── __init__.py
│   └── test_compilation.py        # Verify all pipelines compile
└── .gitignore
```

**Why this structure?** Each control flow pattern is isolated in its own module under `src/patterns/`, making it easy to study one pattern at a time. Shared components live in `src/components/` to avoid duplication. The `pipelines/` directory contains composed pipelines that combine multiple patterns, and `scripts/` provides clear entry points for compilation and submission.

---

## Configuration

The `config/default.yaml` file documents tunable parameters. These values are baked into the pipeline definitions as defaults and can be overridden at runtime through KFP pipeline arguments.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `compilation.output_dir` | Directory for compiled YAML files | `./compiled` |
| `condition.force_flip_result` | Force a coin flip result (empty = random) | `""` |
| `parallel_loop.parallelism` | Max concurrent loop iterations | `10` |
| `exit_handler.message` | Message printed in the exit handler demo | `"Hello World!"` |
| `recursion.max_cache_staleness` | Cache staleness for recursive steps | `"P0D"` |
| `kfp_client.host` | KFP API server endpoint | `http://localhost:8080` |

---

## Detailed Usage

### Step 1: Conditional Branching (`dsl.Condition`)

Gate task execution on runtime output values. Tasks inside a `Condition` block are skipped (not failed) when the condition is false.

```python
from kfp import dsl

with dsl.Condition(flip_task.output == "heads"):
    # These tasks only run when the coin lands on heads
    print_op(message="Got heads!")
```

**Pipelines:** `condition_basic`, `condition_nested`

```bash
python scripts/compile_all.py --pattern conditional
```

### Step 2: Parallel Loops (`dsl.ParallelFor`)

Fan out execution across a list of items. Items can be static or produced dynamically by a preceding component.

```python
from kfp import dsl

with dsl.ParallelFor(items=["a", "b", "c"], parallelism=2) as item:
    process_op(data=item)
```

**Pipelines:** `loop_dynamic_output`, `loop_structured_params`, `loop_static_items`, `loop_parallelism_control`

```bash
python scripts/compile_all.py --pattern parallel_loop
```

### Step 3: Exit Handlers (`dsl.ExitHandler`)

Guarantee that a cleanup or notification task runs after a section of the pipeline, regardless of success or failure.

```python
from kfp import dsl

exit_task = cleanup_op()
with dsl.ExitHandler(exit_task):
    risky_training_op()  # Even if this fails, exit_task runs
```

**Pipeline:** `exit_handler`

```bash
python scripts/compile_all.py --pattern exit_handler
```

### Step 4: Recursive Sub-Pipelines (`@dsl.graph_component`)

Create pipelines that call themselves until a termination condition is met. Always disable caching and guard with `dsl.Condition` to prevent infinite loops.

```python
from kfp import dsl

@dsl.graph_component
def retry_loop(result: str):
    new_result = process_op(data=result)
    new_result.execution_options.caching_strategy.max_cache_staleness = "P0D"
    with dsl.Condition(new_result.output != "done"):
        retry_loop(new_result.output)
```

**Pipeline:** `recursive_loop`

```bash
python scripts/compile_all.py --pattern recursion
```

### Step 5: Combined Control Flow

All patterns composed in a single pipeline: an exit handler wraps a failure-prone section, a parallel loop iterates over expected results, and nested conditions branch based on runtime values.

```bash
python scripts/compile_all.py --pattern combined
python scripts/submit_pipeline.py --pipeline combined_control_flow
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

Tests verify that all pipeline definitions compile to valid KFP IR YAML without needing a running cluster.

### Code Style

This project follows standard Python conventions with type hints on all function signatures. Use any linter compatible with PEP 8.

---

## References

- [Kubeflow Pipelines Repository](https://github.com/kubeflow/pipelines) -- Source implementation
- [KFP SDK Documentation](https://kubeflow-pipelines.readthedocs.io/en/stable/) -- API reference
- [KFP Control Structures Guide](https://www.kubeflow.org/docs/components/pipelines/user-guides/components/) -- Official documentation

---

## License

Apache License 2.0. See the [Kubeflow Pipelines repository](https://github.com/kubeflow/pipelines) for the original license.
