from __future__ import annotations

import argparse
from pathlib import Path

from solve.runner.solve_runner import SolveRunner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the RR.json-driven solve pipeline.")
    parser.add_argument("--rr", required=True, help="Path to RR.json")
    parser.add_argument("--policy", required=True, help="Path to policy.yaml")
    parser.add_argument("--out", required=True, help="Path to output SR.json")
    parser.add_argument(
        "--backend",
        choices=("mock", "claude", "codex"),
        default="mock",
        help="Agent backend to use for reasoning",
    )
    parser.add_argument(
        "--claude-cmd",
        default="claude -p {prompt}",
        help="Command template for Claude CLI. Use {prompt} where the prompt should be injected.",
    )
    parser.add_argument(
        "--codex-cmd",
        default="codex exec {prompt}",
        help="Command template for Codex CLI. Use {prompt} where the prompt should be injected.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    runner = SolveRunner(
        rr_path=Path(args.rr),
        policy_path=Path(args.policy),
        output_path=Path(args.out),
        backend=args.backend,
        claude_command_template=args.claude_cmd,
        codex_command_template=args.codex_cmd,
    )
    runner.run()
    return 0

