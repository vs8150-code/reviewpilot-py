# Reads what changed in a Pull Request
import os
import subprocess


def get_pr_diff(base_ref: str = "origin/main") -> str:
    """Return the git diff between the base branch and HEAD."""
    result = subprocess.run(
        ["git", "diff", base_ref, "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr.strip()}")
    return result.stdout


if __name__ == "__main__":
    base = os.getenv("BASE_REF", "origin/main")
    diff = get_pr_diff(base)
    print(diff[:4000] if diff else "No changes detected.")
