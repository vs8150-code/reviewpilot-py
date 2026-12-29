# Post review comments on GitHub
import json
import os
import urllib.error
import urllib.request

from ask_ai import review_with_gemini
from get_changes import get_pr_diff
from run_checks import run_all_checks


def post_pr_comment(repo: str, issue_number: str, token: str, body: str) -> None:
    url = f"https://api.github.com/repos/{repo}/issues/{issue_number}/comments"
    payload = {"body": body}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": "application/json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"Posted PR comment (HTTP {resp.status}).")
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API error ({exc.code}): {details}") from exc


def main() -> None:
    base_ref = os.getenv("BASE_REF", "origin/main")
    try:
        diff = get_pr_diff(base_ref)
    except RuntimeError as exc:
        diff = f"(Diff unavailable: {exc})"

    findings = run_all_checks(".")
    review_body = review_with_gemini(diff, findings)

    formatted_body = (
        "## ReviewPilot Automated Code Review\n\n"
        f"{review_body}\n\n"
        "<details><summary>Static check findings</summary>\n\n"
        + ("\n".join(f"- `{f}`" for f in findings) if findings else "- None")
        + "\n\n</details>"
    )

    repo = os.getenv("GITHUB_REPOSITORY", "").strip()
    issue_number = os.getenv("PR_NUMBER", "").strip()
    token = os.getenv("GITHUB_TOKEN", "").strip()

    if repo and issue_number and token:
        post_pr_comment(repo, issue_number, token, formatted_body)
    else:
        print("Missing PR context env vars; printing review instead:\n")
        print(formatted_body)


if __name__ == "__main__":
    main()
