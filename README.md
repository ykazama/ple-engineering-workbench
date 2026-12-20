# Engineering Workbench for PLE

The harness runs one model session against the engineering workspace supplied by the PLE evaluator. The submission declares the sponsored GPT-OSS 120B endpoint. The evaluator injects the model name, API URL and credential at runtime.

`serve.py` implements the tool loop and delivery checks. `taskbridge.py` implements the kit's WebSocket protocol. The remaining modules support drawing inspection, spreadsheet search, document generation, IFC geometry and execution of model-authored deliverables. Engineering values come from the task workspace. The service does not read the submission's exported artifacts.

## Local verification

From the [PLE Competition Kit](https://github.com/google-research/ple), run the following commands with this repository checked out beside the kit. Supply the credentials and URL of the local evaluation proxy through the environment.

```sh
uv run python -m kit artifacts ../ple-engineering-workbench
uv run python -m kit check ../ple-engineering-workbench
```

The committed development run generated a landscape revision memo. The harness was evaluated with the PLE kit at commit 5cf736f8b6e6f28eea71cae52de0c3bedaa88fa2. The optional trajectory is omitted to keep the input materials private. The kit's local rubric evaluation awarded 6 of 77 weighted points. That development run used Gemini 3 Flash Preview and the independent Gemini 3.1 Flash Lite Preview rubric judge. This partial score does not measure the sponsored model or the hidden test set. The competition organizers perform their own scoring.

The included license applies to the harness code. Obtain the gated development tasks from Google through the [official dataset](https://huggingface.co/datasets/google/physical-engineerings-last-exam).
