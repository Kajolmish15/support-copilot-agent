import os
from github import Github
from openai import OpenAI

# 1. Initialize GitHub and OpenAI clients using environment variables
gh = Github(os.environ["GITHUB_TOKEN"])
repo = gh.get_repo(os.environ["REPOSITORY"])

# Using gpt-4o-mini for extreme token cost-efficiency and speed
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# Grab the incoming issue details passed from GitHub Actions
issue_number = int(os.environ["ISSUE_NUMBER"])
issue_title = os.environ["ISSUE_TITLE"]
issue_body = os.environ["ISSUE_BODY"]

print(f"Analyzing Support Ticket #{issue_number}: {issue_title}")

def search_past_tickets(title):
    """Token-optimized: fetch only top 2 closed issues and truncate bodies."""
    try:
        # Search for closed issues in the same repo matching keywords from the title
        keyword = title.split()[0] if title else ""
        query_str = f"repo:{os.environ['REPOSITORY']} type:issue state:closed {keyword}"
        issues = gh.search_issues(query=query_str)
        
        past_results = []
        for issue in list(issues)[:2]: # STRICT LIMIT: Max 2 issues to save input tokens
            snippet = issue.body[:150] if issue.body else "No description"
            past_results.append(f"- #{issue.number}: {issue.title} | Resolution snippet: {snippet}...")
            
        return "\n".join(past_results) if past_results else "No similar past tickets found."
    except Exception as e:
        return f"Search skipped: {str(e)}"

def get_lean_docs():
    """Token-optimized: read only the first 300 characters of each markdown doc."""
    docs_summary = ""
    docs_path = "docs/"
    if os.path.exists(docs_path):
        for file in os.listdir(docs_path):
            if file.endswith(".md"):
                file_path = os.path.join(docs_path, file)
                with open(file_path, "r", encoding="utf-8") as f:
                    # STRICT CHARACTER CAP: Read only first 300 chars to avoid token bloat
                    content = f.read()[:300]
                    docs_summary += f"\n[Doc: {file}]\n{content}...\n"
    return docs_summary if docs_summary else "No internal docs found."

# Gather lean context
print("Gathering past tickets context...")
past_context = search_past_tickets(issue_title)

print("Gathering lean internal documentation...")
docs_context = get_lean_docs()

# Highly structured, concise prompt to minimize input/output tokens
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

print("Calling OpenAI API (gpt-4o-mini)...")
# Call model with strict max_tokens limit to control costs and output size
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "Be concise, analytical, and token-efficient."},
        {"role": "user", "content": prompt}
    ],
    max_tokens=300, # STRICT OUTPUT TOKEN CAP: Keeps responses short and cheap
    temperature=0.1
)

agent_comment = response.choices.message.content

print("Posting comment back to GitHub issue...")
# Post the generated report back to the GitHub issue
issue = repo.get_issue(number=issue_number)
final_comment = f"🤖 **Support Copilot Triage Report**\n\n{agent_comment}"
issue.create_comment(final_comment)

print("Triage comment successfully posted!")
