#!/usr/bin/env python3

import os
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

JIRA_URL = os.getenv('JIRA_URL')
JIRA_USERNAME = os.getenv('JIRA_USERNAME')
JIRA_PASSWORD = os.getenv('JIRA_PASSWORD')
JQL = os.getenv('JIRA_JQL')

mcp = FastMCP("Jira")

FIELDS = [
    "summary",
    "description",
    "status",
    "priority",
    "issuetype",
    "customfield_10016",
    "comment",
    "labels",
    "components",
    "subtasks",
]


def _auth():
    return HTTPBasicAuth(JIRA_USERNAME, JIRA_PASSWORD)


def _search(jql: str, max_results: int = 50) -> list:
    url = f"{JIRA_URL}/rest/api/2/search"
    response = requests.get(
        url,
        auth=_auth(),
        headers={"Accept": "application/json"},
        params={"jql": jql, "maxResults": max_results, "fields": FIELDS},
    )
    response.raise_for_status()
    return response.json().get("issues", [])


def _format_issue(issue: dict) -> str:
    fields = issue["fields"]
    key = issue["key"]
    summary = fields.get("summary", "—")
    status = fields.get("status", {}).get("name", "—")
    priority = fields.get("priority", {}).get("name", "—")
    issue_type = fields.get("issuetype", {}).get("name", "—")
    story_points = fields.get("customfield_10016") or "—"
    labels = ", ".join(fields.get("labels", [])) or "—"
    description = fields.get("description") or "—"

    comments = fields.get("comment", {}).get("comments", [])
    last_comments = comments[-3:] if comments else []

    subtasks = fields.get("subtasks", [])
    subtask_list = [f"  - [{s['key']}] {s['fields']['summary']}" for s in subtasks]

    lines = [
        f"{'=' * 60}",
        f"[{key}] {summary}",
        f"{'=' * 60}",
        f"Type:         {issue_type}",
        f"Status:       {status}",
        f"Priority:     {priority}",
        f"Story Points: {story_points}",
        f"Labels:       {labels}",
        f"",
        f"Description:",
        f"{str(description)[:5000]}{'...' if len(str(description)) > 5000 else ''}",
    ]

    if subtask_list:
        lines += ["", "Subtasks:"] + subtask_list

    if last_comments:
        lines += ["", "Last comments:"]
        for c in last_comments:
            author = c.get("author", {}).get("displayName", "?")
            body = c.get("body", "")[:300]
            lines.append(f"  [{author}]: {body}")

    lines.append("")
    return "\n".join(lines)


@mcp.tool()
def get_my_tasks() -> str:
    """Get current Jira tasks using the JQL query from .env"""
    issues = _search(JQL)
    if not issues:
        return "No issues found."
    return f"Found {len(issues)} issue(s)\n\n" + "\n".join(_format_issue(i) for i in issues)


@mcp.tool()
def get_issue(key: str) -> str:
    """Get a specific Jira issue by key (e.g. PROJ-1234)"""
    issues = _search(f"key = {key}")
    if not issues:
        return f"Issue {key} not found."
    return _format_issue(issues[0])


@mcp.tool()
def search_issues(jql: str, max_results: int = 20) -> str:
    """Search Jira issues by custom JQL query"""
    issues = _search(jql, max_results)
    if not issues:
        return "No issues found."
    return f"Found {len(issues)} issue(s)\n\n" + "\n".join(_format_issue(i) for i in issues)


@mcp.tool()
def add_comment(key: str, comment: str) -> str:
    """Add a comment to a Jira issue by key (e.g. PROJ-1234)"""
    url = f"{JIRA_URL}/rest/api/2/issue/{key}/comment"
    response = requests.post(
        url,
        auth=_auth(),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        json={"body": comment},
    )
    response.raise_for_status()
    return f"Comment added to {key}."


if __name__ == "__main__":
    mcp.run()
