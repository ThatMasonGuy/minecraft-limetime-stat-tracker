"""Check the CurseForge summary and description. Only the long description can be written."""

import http.client
import json
import os
import re
import secrets
from html.parser import HTMLParser

from runtime import ROOT, properties
from store_page import COPY, Page, project_token, read_page, run_cli

AGENT = "ThatMasonGuy/minecraft-limetime-stat-tracker (project page)"


class RenderedBody(HTMLParser):
    """Recover the listing's Markdown formatting from CurseForge's rendered HTML."""

    START = {"p": "\n", "h2": "\n## ", "li": "\n- ", "ul": "\n",
             "strong": "**", "em": "*", "code": "`", "br": "\n"}
    END = {"p": "\n", "h2": "\n", "li": "\n", "ul": "\n", "strong": "**", "em": "*", "code": "`"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts.append("[")
        else:
            self.parts.append(self.START.get(tag, f"<{tag}>"))

    def handle_endtag(self, tag):
        if tag == "a":
            self.parts.append(f"]({self.href})")
            self.href = None
        else:
            self.parts.append(self.END.get(tag, f"</{tag}>"))

    def handle_data(self, data):
        # Literal Markdown showing on the site must not count as rendered markup.
        self.parts.append(re.sub(r"(?m)(^## |^- |`|\*\*|\]\()", r"\\\1", data))


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def get_json(host, path, headers):
    conn = http.client.HTTPSConnection(host, timeout=30)
    try:
        conn.request("GET", path, headers={"User-Agent": AGENT, "Accept": "application/json", **headers})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"{host} returned HTTP {response.status}")
        result = json.load(response)
        if not isinstance(result, dict):
            raise ValueError(f"Unexpected project response from {host}")
        return result
    finally:
        conn.close()


def public_page(project, slug):
    if os.environ.get("CURSEFORGE_CORE_API_KEY"):
        # The official read API and the author API use separate credentials.
        headers = {"x-api-key": project_token("CURSEFORGE_CORE_API_KEY")}
        path = f"/v1/mods/{project}"
        info = get_json("api.curseforge.com", path, headers)["data"]
        if (not isinstance(info, dict) or info["id"] != int(project)
                or info["slug"] != slug or info["gameId"] != 432):
            raise ValueError("CurseForge project ID, slug or game mismatch")
        body = get_json("api.curseforge.com", path + "/description", headers)["data"]
    else:
        # CFWidget caches public data. Never send it any credentials.
        info = get_json("api.cfwidget.com", f"/{project}", {})
        url = f"https://www.curseforge.com/minecraft/mc-mods/{slug}"
        if (info["id"] != int(project) or info["game"] != "minecraft"
                or not isinstance(info["urls"], dict) or info["urls"]["curseforge"] != url):
            raise ValueError("CurseForge project ID, URL or game mismatch")
        body = info["description"]
    if not all(isinstance(field, str) and field.strip() for field in (info["summary"], body)):
        raise ValueError("Missing CurseForge summary or description")
    rendered = RenderedBody()
    rendered.feed(body)
    rendered.close()
    return Page(info["summary"], "".join(rendered.parts))


def update_description(project, body):
    # Community-used author endpoint. Send one metadata field, no jar or summary.
    boundary = secrets.token_hex(24)
    metadata = json.dumps({"description": body, "descriptionType": "markdown"})
    payload = (f'--{boundary}\r\nContent-Disposition: form-data; name="metadata"\r\n\r\n'
               f'{metadata}\r\n--{boundary}--\r\n').encode()
    headers = {"User-Agent": AGENT, "X-Api-Token": project_token("CURSEFORGE_TOKEN"),
               "Content-Type": f"multipart/form-data; boundary={boundary}"}
    conn = http.client.HTTPSConnection("minecraft.curseforge.com", timeout=30)
    try:
        conn.request("POST", f"/api/projects/{project}/update-project", payload, headers)
        response = conn.getresponse()
        if not 200 <= response.status < 300 or "text/html" in response.getheader("Content-Type", "").lower():
            raise RuntimeError(f"Unexpected CurseForge update response (HTTP {response.status})")
    finally:
        conn.close()


def sync(apply=False):
    config = properties(ROOT / "gradle.properties")
    project, slug = config["curseforge_project_id"], config["archives_base_name"]
    if (project, slug) != ("1866989", "lifetime-stat-tracker"):
        raise ValueError("Verify the changed CurseForge project ID and slug before syncing")
    desired = read_page()
    if not os.environ.get("CURSEFORGE_CORE_API_KEY"):
        print("Using public CFWidget data, which can be cached for an hour.")
    live = public_page(project, slug)
    body_differs = lines(live.body) != lines(desired.body)
    if body_differs:
        print(f"CurseForge {project} description differs")
    if live.summary != desired.summary:
        print("CurseForge summary differs. Check General in the author portal for this field.")
    if body_differs and apply:
        print("Submitting the description once. Recheck without --apply before any retry.")
        update_description(project, desired.body)
        live = public_page(project, slug)
        if lines(live.body) != lines(desired.body):
            raise RuntimeError("Description still unverified. Allow for caching and moderation, then recheck.")
        if live.summary != desired.summary:
            raise RuntimeError("Description verified. Summary still differs. Check General in the author portal.")
    elif body_differs or live.summary != desired.summary:
        return 1
    print(f"CurseForge {project} summary and rendered description match {COPY.name}")
    return 0


if __name__ == "__main__":
    run_cli(sync, __doc__)
