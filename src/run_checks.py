#Runs basic checks befoure AI
import ast
from pathlib import Path


def check_python_file(path: Path) -> list[str]:
    """Run basic AST checks on a Python file and return findings."""
    findings: list[str] = []
    source = path.read_text(encoding="utf-8")

    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [f"{path}:{exc.lineno}: SyntaxError: {exc.msg}"]

    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            findings.append(
                f"{path}:{node.lineno}: Potential division-by-zero risk (ensure divisor is checked)."
            )

    return findings


def run_all_checks(root: str = ".") -> list[str]:
    """Check Python files in the repo (excluding .git and virtualenvs)."""
    root_path = Path(root)
    all_findings: list[str] = []

    for py_file in sorted(root_path.rglob("*.py")):
        parts = set(py_file.parts)
        if ".git" in parts or "venv" in parts or ".venv" in parts:
            continue
        all_findings.extend(check_python_file(py_file))

    return all_findings


if __name__ == "__main__":
    findings = run_all_checks()
    if findings:
        print("Check findings:")
        for item in findings:
            print(f"- {item}")
    else:
        print("No static check findings.")
