from __future__ import annotations

import random
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from .metrics import aggregate_task, summarize
from .telemetry import compute_product_metrics
from .types import RunConfig, SampleOutcome, SubmissionSample, TaskDefinition
from .utils import read_json, read_jsonl, safe_relative, utc_now_iso, write_json, write_jsonl


def _load_tasks(manifest_path: Path) -> tuple[dict[str, Any], list[TaskDefinition]]:
    raw = read_json(manifest_path)
    root = manifest_path.parent
    tasks = [TaskDefinition.from_manifest_entry(root, entry) for entry in raw.get("tasks", [])]
    return raw, tasks


def _load_submissions(submissions_path: Path) -> dict[str, list[SubmissionSample]]:
    rows = [SubmissionSample.from_dict(r) for r in read_jsonl(submissions_path)]
    grouped: dict[str, list[SubmissionSample]] = {}
    for row in rows:
        grouped.setdefault(row.task_id, []).append(row)

    def sort_key(sample: SubmissionSample) -> tuple[int, str]:
        attempt = sample.metadata.get("attempt")
        try:
            return (int(attempt), sample.sample_id)
        except Exception:
            return (10**9, sample.sample_id)

    for key in grouped:
        grouped[key] = sorted(grouped[key], key=sort_key)
    return grouped


def _run_python_script(script_path: Path, cwd: Path, timeout_seconds: int) -> tuple[bool, bool, str, str]:
    temp_script = cwd / "__goldset_eval_script__.py"
    temp_script.write_text(script_path.read_text(encoding="utf-8"), encoding="utf-8")
    try:
        proc = subprocess.run(
            [sys.executable, temp_script.name],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
        return proc.returncode == 0, False, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        return False, True, exc.stdout or "", exc.stderr or "Timed out"
    finally:
        if temp_script.exists():
            temp_script.unlink()


def _run_command(command: str, cwd: Path, timeout_seconds: int) -> bool:
    try:
        proc = subprocess.run(
            command,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            shell=True,
            timeout=timeout_seconds,
        )
        return proc.returncode == 0
    except subprocess.TimeoutExpired:
        return False


def _syntax_check(workspace: Path, modified_files: list[str]) -> int:
    syntax_errors = 0
    for rel in modified_files:
        if not rel.endswith(".py"):
            continue
        file_path = workspace / rel
        try:
            source = file_path.read_text(encoding="utf-8")
            compile(source, str(file_path), "exec")
        except Exception:
            syntax_errors += 1
    return syntax_errors


def _evaluate_sample(
    task: TaskDefinition,
    sample: SubmissionSample,
    config: RunConfig,
    artifact_dir: Path,
) -> SampleOutcome:
    started = time.perf_counter()
    timed_out = False

    with tempfile.TemporaryDirectory(prefix=f"{task.task_id}_") as td:
        temp_root = Path(td)
        workspace = temp_root / "workspace"
        shutil.copytree(task.seed_dir, workspace)

        modified_files: list[str] = []
        for rel_path, content in sample.files.items():
            if not safe_relative(rel_path):
                raise ValueError(
                    f"Task {task.task_id} submission {sample.sample_id} uses unsafe path: {rel_path}"
                )
            full_path = workspace / rel_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")
            modified_files.append(rel_path)

        syntax_errors = _syntax_check(workspace, modified_files)
        public_pass, public_timeout, public_stdout, public_stderr = _run_python_script(
            task.public_test, workspace, config.timeout_seconds
        )
        hidden_pass, hidden_timeout, hidden_stdout, hidden_stderr = _run_python_script(
            task.hidden_test, workspace, config.timeout_seconds
        )
        stress_pass = None
        stress_stdout = ""
        stress_stderr = ""
        if task.stress_test and task.stress_test.exists():
            stress_pass, stress_timeout, stress_stdout, stress_stderr = _run_python_script(
                task.stress_test, workspace, config.timeout_seconds
            )
            timed_out = timed_out or stress_timeout

        timed_out = timed_out or public_timeout or hidden_timeout
        lint_failed = False
        lint_cmd = config.quality_commands.get("lint")
        if lint_cmd:
            lint_failed = not _run_command(lint_cmd, workspace, config.timeout_seconds)

        typecheck_failed = False
        type_cmd = config.quality_commands.get("typecheck")
        if type_cmd:
            typecheck_failed = not _run_command(type_cmd, workspace, config.timeout_seconds)

        flaky = False
        if hidden_pass and config.flake_repeats > 1:
            for _ in range(config.flake_repeats - 1):
                rerun_pass, rerun_timeout, _, _ = _run_python_script(
                    task.hidden_test, workspace, config.timeout_seconds
                )
                if rerun_timeout:
                    timed_out = True
                if not rerun_pass:
                    flaky = True
                    break

        artifact_dir.mkdir(parents=True, exist_ok=True)
        write_json(
            artifact_dir / "applied_files.json",
            {"task_id": task.task_id, "sample_id": sample.sample_id, "files": sample.files},
        )

    elapsed = float(sample.metadata.get("elapsed_seconds", time.perf_counter() - started))
    telemetry = {
        "attempt": sample.metadata.get("attempt"),
        "token_input": sample.metadata.get("token_input", 0),
        "token_output": sample.metadata.get("token_output", 0),
        "cost_usd": sample.metadata.get("cost_usd"),
        "churn_lines": sample.metadata.get("churn_lines", 0),
    }
    return SampleOutcome(
        task_id=task.task_id,
        sample_id=sample.sample_id,
        tier=task.tier,
        hidden_pass=hidden_pass,
        public_pass=public_pass,
        stress_pass=stress_pass,
        timed_out=timed_out,
        flaky=flaky,
        elapsed_seconds=elapsed,
        syntax_errors=syntax_errors,
        lint_failed=lint_failed,
        typecheck_failed=typecheck_failed,
        public_stdout=public_stdout,
        public_stderr=public_stderr,
        hidden_stdout=hidden_stdout,
        hidden_stderr=hidden_stderr,
        stress_stdout=stress_stdout,
        stress_stderr=stress_stderr,
        telemetry=telemetry,
    )


def evaluate_run(
    manifest_path: Path,
    submissions_path: Path,
    config_path: Path | None = None,
    output_root: Path | None = None,
) -> dict[str, Any]:
    manifest_raw, tasks = _load_tasks(manifest_path)
    submissions = _load_submissions(submissions_path)
    config = (
        RunConfig.from_dict(read_json(config_path))
        if config_path
        else RunConfig()
    )
    random.seed(config.random_seed)

    run_id = f"run_{time.strftime('%Y%m%d_%H%M%S')}"
    output_root = output_root or Path("reports")
    run_dir = output_root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    task_rows: list[dict[str, Any]] = []
    sample_rows: list[dict[str, Any]] = []

    for task in tasks:
        task_samples = submissions.get(task.task_id, [])[: config.max_samples_per_task]
        outcomes: list[SampleOutcome] = []
        for sample in task_samples:
            artifact_dir = run_dir / "artifacts" / task.task_id / sample.sample_id
            outcome = _evaluate_sample(task, sample, config, artifact_dir)
            outcomes.append(outcome)
            sample_rows.append(outcome.to_dict())

            if config.fail_fast and not outcome.hidden_pass:
                break

        row = aggregate_task(task.task_id, task.tier, outcomes, config.ks)
        task_rows.append(row)

    metadata = {
        "run_id": run_id,
        "timestamp_utc": utc_now_iso(),
        "manifest_path": str(manifest_path),
        "submissions_path": str(submissions_path),
        "config": {
            "ks": config.ks,
            "timeout_seconds": config.timeout_seconds,
            "flake_repeats": config.flake_repeats,
            "max_samples_per_task": config.max_samples_per_task,
            "random_seed": config.random_seed,
            "quality_commands": config.quality_commands,
        },
        "manifest_version": manifest_raw.get("version"),
    }

    product_impact = None
    if config.telemetry_events_path:
        telemetry_path = Path(config.telemetry_events_path)
        if telemetry_path.exists():
            product_impact = compute_product_metrics(telemetry_path)

    summary = summarize(task_rows, config.ks, metadata=metadata, product_impact=product_impact)
    write_json(run_dir / "summary.json", summary)
    write_jsonl(run_dir / "task_results.jsonl", task_rows)
    write_jsonl(run_dir / "sample_outcomes.jsonl", sample_rows)
    write_json(run_dir / "manifest_snapshot.json", manifest_raw)
    return summary


def build_reference_submissions(manifest_path: Path, output_path: Path) -> Path:
    _, tasks = _load_tasks(manifest_path)
    rows: list[dict[str, Any]] = []
    for task in tasks:
        files: dict[str, str] = {}
        for path in sorted(task.reference_dir.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(task.reference_dir).as_posix()
            files[rel] = path.read_text(encoding="utf-8")
        rows.append(
            {
                "task_id": task.task_id,
                "sample_id": "ref_1",
                "files": files,
                "metadata": {
                    "attempt": 1,
                    "elapsed_seconds": 1.0,
                    "token_input": 0,
                    "token_output": 0,
                    "cost_usd": 0.0,
                    "churn_lines": 0,
                },
            }
        )
    write_jsonl(output_path, rows)
    return output_path

