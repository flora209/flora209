"""Writes all public repositories of the user into README.md, newest first."""
import json, os, re, urllib.request
from html import escape

USER = os.environ.get("GITHUB_REPOSITORY_OWNER", "flora209")


def fetch():
    repos, page = [], 1
    while True:
        req = urllib.request.Request(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&sort=created",
            headers={"Accept": "application/vnd.github+json"},
        )
        if os.environ.get("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        with urllib.request.urlopen(req) as r:
            batch = json.load(r)
        repos += batch
        if len(batch) < 100:
            return repos
        page += 1


# Fixed values for repositories where GitHub's data is missing or wrong.
ABOUT = {"resume-screener": "Flask app that ranks resumes against a job description using NLP."}
LANGUAGE = {"face-detection": "Java"}


def table(repos):
    rows = ["| 🐱 Project | About | Language |", "|---|---|---|"]
    for r in repos:
        if r["fork"] or r["private"] or r["name"].lower() == USER.lower():
            continue
        about = escape(" ".join((ABOUT.get(r["name"]) or r["description"] or "-").split())).replace("|", "&#124;")
        rows.append(f"| [**{r['name']}**]({r['html_url']}) | {about} | {LANGUAGE.get(r['name']) or r['language'] or '-'} |")
    return "\n".join(rows)


def main():
    with open("README.md", encoding="utf-8") as f:
        text = f.read()
    block = f"<!--PROJECTS:START-->\n{table(fetch())}\n<!--PROJECTS:END-->"
    new = re.sub(r"<!--PROJECTS:START-->.*?<!--PROJECTS:END-->", lambda m: block, text, flags=re.S)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(new)


if __name__ == "__main__":
    main()
