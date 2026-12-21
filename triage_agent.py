import os
from github import Github
from openai import OpenAI

# 1. Initialize GitHub Client
gh = Github(os.environ["GITHUB_TOKEN"])
repo = gh.get_repo(os.environ["REPOSITORY"])

# 2. Use GitHub's FREE Models endpoint (powered by your GitHub Actions token)
client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=os.environ["GITHUB_TOKEN"], # Uses the built-in GitHub secret automatically!
)

# Grab incoming issue details
issue_number = int(os.environ["ISSUE_NUMBER"])
issue_title = os.environ["ISSUE_TITLE"]
issue_body = os.environ["ISSUE_BODY"]

print(f"Analyzing Support Ticket #{issue_number}: {issue_title}")

def search_past_tickets(title):
    try:
        keyword = title.split()[0] if title else ""
        query_str = f"repo:{os.environ['REPOSITORY']} type:issue state:closed {keyword}"
        issues = gh.search_issues(query=query_str)
        past_results = []
        for issue in list(issues)[:2]:
            snippet = issue.body[:150] if issue.body else "No description"
            past_results.append(f"- #{issue.number}: {issue.title} | Resolution: {snippet}...")
        return "\n".join(past_results) if past_results else "No similar past tickets found."
    except Exception as e:
        return f"Search skipped: {str(e)}"

def get_lean_docs():
    docs_summary = ""
    docs_path = "docs/"
    if os.path.exists(docs_path):
        for file in os.listdir(docs_path):
            if file.endswith(".md"):
                with open(os.path.join(docs_path, file), "r", encoding="utf-8") as f:
                    content = f.read()[:300]
                    docs_summary += f"\n[Doc: {file}]\n{content}...\n"
    return docs_summary if docs_summary else "No internal docs found."

past_context = search_past_tickets(issue_title)
docs_context = get_lean_docs()

prompt = f"""
You are an expert Support BA. Analyze this support ticket using ONLY the provided context.

TICKET:
Title: {issue_title}
Body: {issue_body}

PAST TICKETS:
{past_context}

INTERNAL DOCS:
{docs_context}

Respond in 3 brief bulleted sections using Markdown:
1. **Similar Past Issue:** (Yes/No with reference if found)
2. **Standard Process/Guidance:** (1-2 sentences referencing internal docs)
3. **Probable Root Cause & Next Step:** (Concise hypothesis)
"""

print("Calling GitHub Free Models endpoint (gpt-4o-mini)...")
response = client.chat.completions.create(
    model="gpt-4o-mini", # GitHub models supports gpt-4o-mini for free!
    messages=[
        {"role": "system", "content": "Be concise, analytical, and token-efficient."},
        {"role": "user", "content": prompt}
    ],
    max_tokens=300,
    temperature=0.1
)

agent_comment = response.choices.message.content

print("Posting comment back to GitHub issue...")
issue = repo.get_issue(number=issue_number)
issue.create_comment(f"🤖 **Support Copilot Triage Report**\n\n{agent_comment}")
print("Triage comment successfully posted!")
