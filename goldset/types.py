from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class TaskDefinition:
    task_id: str
    tier: str
    task_type: str
    title: str
    difficulty: str
    task_dir: Path
    prompt_path: Path
    seed_dir: Path
    public_test: Path
    hidden_test: Path
    stress_test: Path | None
    reference_dir: Path
    scorer: str
    provenance: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def from_manifest_entry(root: Path, entry: dict[str, Any]) -> "TaskDefinition":
        task_dir = root / entry["task_dir"]
        stress_rel = entry.get("stress_test")
        return TaskDefinition(
            task_id=entry["task_id"],
            tier=entry["tier"],
            task_type=entry["type"],
            title=entry["title"],
            difficulty=entry["difficulty"],
            task_dir=task_dir,
            prompt_path=task_dir / entry.get("prompt", "prompt.txt"),
            seed_dir=task_dir / entry.get("seed_dir", "seed"),
            public_test=task_dir / entry.get("public_test", "tests_public.py"),
            hidden_test=task_dir / entry.get("hidden_test", "tests_hidden.py"),
            stress_test=task_dir / stress_rel if stress_rel else None,
            reference_dir=task_dir / entry.get("reference_dir", "reference"),
            scorer=entry.get("scorer", "python_script"),
            provenance=entry.get("provenance", {}),
        )


@dataclass
class RunConfig:
    ks: list[int] = field(default_factory=lambda: [1, 3, 5])
    timeout_seconds: int = 20
    flake_repeats: int = 3
    max_samples_per_task: int = 5
    random_seed: int = 42
    quality_commands: dict[str, str | None] = field(
        default_factory=lambda: {"lint": None, "typecheck": None}
    )
    telemetry_events_path: str | None = None
    fail_fast: bool = False

    @staticmethod
    def from_dict(data: dict[str, Any]) -> "RunConfig":
        return RunConfig(
            ks=list(data.get("ks", [1, 3, 5])),
            timeout_seconds=int(data.get("timeout_seconds", 20)),
            flake_repeats=int(data.get("flake_repeats", 3)),
            max_samples_per_task=int(data.get("max_samples_per_task", 5)),
            random_seed=int(data.get("random_seed", 42)),
            quality_commands=dict(
                data.get("quality_commands", {"lint": None, "typecheck": None})
            ),
            telemetry_events_path=data.get("telemetry_events_path"),
            fail_fast=bool(data.get("fail_fast", False)),
        )


@dataclass
class SubmissionSample:
    task_id: str
    sample_id: str
    files: dict[str, str]
    metadata: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def from_dict(item: dict[str, Any]) -> "SubmissionSample":
        sample_id = str(item.get("sample_id", "0"))
        files = item.get("files", {})
        if not isinstance(files, dict):
            raise ValueError("Submission field 'files' must be an object mapping path->content.")
        return SubmissionSample(
            task_id=str(item["task_id"]),
            sample_id=sample_id,
            files={str(k): str(v) for k, v in files.items()},
            metadata=dict(item.get("metadata", {})),
        )


@dataclass
class SampleOutcome:
    task_id: str
    sample_id: str
    tier: str
    hidden_pass: bool
    public_pass: bool
    stress_pass: bool | None
    timed_out: bool
    flaky: bool
    elapsed_seconds: float
    syntax_errors: int
    lint_failed: bool
    typecheck_failed: bool
    public_stdout: str
    public_stderr: str
    hidden_stdout: str
    hidden_stderr: str
    stress_stdout: str
    stress_stderr: str
    telemetry: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id,
            "sample_id": self.sample_id,
            "tier": self.tier,
            "hidden_pass": self.hidden_pass,
            "public_pass": self.public_pass,
            "stress_pass": self.stress_pass,
            "timed_out": self.timed_out,
            "flaky": self.flaky,
            "elapsed_seconds": self.elapsed_seconds,
            "syntax_errors": self.syntax_errors,
            "lint_failed": self.lint_failed,
            "typecheck_failed": self.typecheck_failed,
            "public_stdout": self.public_stdout,
            "public_stderr": self.public_stderr,
            "hidden_stdout": self.hidden_stdout,
            "hidden_stderr": self.hidden_stderr,
            "stress_stdout": self.stress_stdout,
            "stress_stderr": self.stress_stderr,
            "telemetry": self.telemetry,
        }

