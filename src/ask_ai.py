# Send changes to AI for Review
import json
import os
import urllib.error
import urllib.request


def build_review_prompt(diff: str, findings: list[str]) -> str:
    findings_text = "\n".join(f"- {item}" for item in findings) or "- None"
    clipped_diff = diff[:12000] if diff else "No diff available."
    return (
        "You are ReviewPilot, a concise Python code reviewer.\n"
        "Review the PR diff and static check findings below.\n"
        "Highlight real bugs, security/edge-case risks (like division by zero), "
        "and actionable fixes.\n\n"
        f"Static check findings:\n{findings_text}\n\n"
        f"Git diff:\n{clipped_diff}\n"
    )


def review_with_gemini(diff: str, findings: list[str]) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    prompt = build_review_prompt(diff, findings)

    if not api_key:
        return (
            "### ReviewPilot Summary (offline mode — no GEMINI_API_KEY set)\n"
            f"**Findings:** {len(findings)}\n"
            + ("\n".join(f"- {f}" for f in findings) if findings else "- No static findings.")
        )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API error ({exc.code}): {body}") from exc

    candidates = data.get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
    text = "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()
    return text or "AI returned an empty review."


if __name__ == "__main__":
    print(review_with_gemini("", ["calculator.py:6: Potential division-by-zero risk"]))
