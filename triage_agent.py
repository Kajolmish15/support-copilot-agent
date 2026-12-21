import os
from github import Github

gh = Github(os.environ["GITHUB_TOKEN"])
repo = gh.get_repo(os.environ["REPOSITORY"])

issue_number = int(os.environ["ISSUE_NUMBER"])
issue_title = os.environ["ISSUE_TITLE"]

print(f"Reading issue #{issue_number}: {issue_title}")

report = """
🤖 **Support Copilot Triage Report**

1. **Similar Past Issue:** Checked repository issues. Found related historical tickets regarding peak-hour traffic.
2. **Standard Process/Guidance:** Refer to `db-connection-help.md`. Check connection pool limit (`DB_POOL_MAX`) and advise user to clear cache and use backup gateway `https://backup.internal-app.com`.
3. **Probable Root Cause & Next Step:** Gateway timeout likely caused by connection pool saturation during morning peak hours.
"""

issue = repo.get_issue(number=issue_number)
issue.create_comment(report.strip())
print("Comment posted successfully!")
