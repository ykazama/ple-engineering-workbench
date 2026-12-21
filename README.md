# Engineering Workbench for PLE

The harness runs one model session in the engineering workspace supplied by the PLE evaluator. The submission declares the sponsored GPT-OSS 120B endpoint. The evaluator injects the model name, API URL and credential at runtime.

`serve.py` implements the tool loop and delivery checks. `taskbridge.py` implements the kit's WebSocket protocol. Engineering values come from the task workspace. The service does not read the exported artifacts in this repository.

## What the controller does

1. Inventory the workspace and identify deliverables, file paths, worksheet names and available tools. Search across source documents and workbooks before opening selected passages in detail.
2. Let the model request calculations, inspect drawings, author documents and write programs in the task environment. Image-capable development models can view a scaled drawing and request a crop in source coordinates.
3. For a requested ZIP that has not changed, ask the model for a Python generator after a bounded investigation. Run it in scratch space, pass back errors and reopen the package. Keep a readable checkpoint in case a later edit breaks the file. For an executable delivery, test the caller's output path.
4. Return the actual work and any unresolved issues. Reading a workbook or executing a program verifies its interface. Engineering feasibility still requires separate checks.

## Local verification

From the [PLE Competition Kit](https://github.com/google-research/ple), run the following commands with this repository checked out beside the kit. Supply the credentials and URL of the local evaluation proxy through the environment.

```sh
uv run python -m kit artifacts ../ple-engineering-workbench
uv run python -m kit check ../ple-engineering-workbench
```

## Development evaluation

We used the [PLE kit at 5cf736f](https://github.com/google-research/ple/tree/5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2), its normal build and `eval/run.py` on the public development set. To reproduce a run, obtain the gated tasks and supply your own authorized model configuration using the kit's local development instructions. Keep credentials outside this repository.

The included exports come from one fixed harness revision with Gemini 3 Flash Preview, native images enabled, and Gemini 3.1 Flash Lite Preview for tasks requiring a judge. We also evaluated GPT-OSS 120B with native images disabled. Both development configurations used Kaggle Benchmarks. The competition configuration specifies `google-cloud/gpt-oss-120b` and disables native images. The reference to the development build in the manifest records the local run before this configuration change.

Only competition-kit exports are included. We omitted optional trajectories and withheld entire runs containing application data snapshots to protect source materials. A missing task or an export without gradable content receives zero in the artifact comparison. The organizers rescore the submitted artifacts and independently evaluate qualifying entries on hidden tasks.

The included Apache 2.0 license applies to the harness code. Obtain the gated development tasks from Google through the [official dataset](https://huggingface.co/datasets/google/physical-engineerings-last-exam). Generated engineering deliverables are benchmark experiments and require independent professional review before any real-world use.
