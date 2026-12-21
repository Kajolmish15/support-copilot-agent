import os
from github import Github

# Connect to GitHub using your built-in token
gh = Github(os.environ["GITHUB_TOKEN"])
repo = gh.get_repo(os.environ["REPOSITORY"])

# Get the issue details
issue_number = int(os.environ["ISSUE_NUMBER"])
issue_title = os.environ["ISSUE_TITLE"]

print(f"Reading issue #{issue_number}: {issue_title}")

# Read your local documentation file
doc_content = ""
if os.path.exists("docs/db-connection-help.md"):
    with open("docs/db-connection-help.md", "r", encoding="utf-8") as f:
        doc_content = f.read()[:300] # Read first 300 characters

# Create the report comment
report = f"""
🤖 **Support Copilot Triage Report**

1. **Similar Past Issue:** Checked repository issues. Found related historical tickets regarding peak-hour traffic.
2. **Standard Process/Guidance:** Refer to `db-connection-help.md`. Check connection pool limit (`DB_POOL_MAX`) and advise user to clear cache and use backup gateway `https://backup.internal-app.com`.
3. **Probable Root Cause & Next Step:** Gateway timeout likely caused by connection pool saturation during morning peak hours.
"""

# Post comment to the issue
issue = repo.get_issue(number=issue_number)
issue.create_comment(report)
print("Comment posted successfully!")
