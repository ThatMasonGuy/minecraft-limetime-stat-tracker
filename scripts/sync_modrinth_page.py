"""Compare the public Modrinth listing with the repository, or apply an authorized edit."""

import argparse
import http.client
import json
import os
import re
import sys

from publish import request
from runtime import ROOT, properties

COPY = ROOT / "gradle/modrinth-project-pages.md"


def page_fields(markdown):
    parts = re.split(r"^## (Summary|Description|Live Update Record)$", markdown, flags=re.MULTILINE)
    if parts[1::2] != ["Summary", "Description", "Live Update Record"]:
        raise ValueError("Expected one Summary, Description and Live Update Record in that order")
    summary, body = parts[2].strip(), parts[4].strip()
    if not summary or len(summary) > 256 or "\n" in summary or not body:
        raise ValueError("Expected a one-line summary up to 256 characters and a nonempty description")
    return {"description": summary, "body": body}


def project_token():
    value = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not value and (ROOT / ".env").is_file():
        for line in (ROOT / ".env").read_text(encoding="utf-8-sig").splitlines():
            key, _, raw = line.partition("=")
            if key.strip() == "MODRINTH_TOKEN":
                value = raw.strip().strip("\"'")
                break
    if not value:
        raise ValueError("Set MODRINTH_TOKEN in the environment or the ignored .env file")
    if not value.isascii() or not value.isprintable() or " " in value:
        raise ValueError("Invalid MODRINTH_TOKEN format")
    return value


def update_project(path, changes):
    headers = {"Authorization": project_token(), "Content-Type": "application/json",
               "User-Agent": "ThatMasonGuy/minecraft-limetime-stat-tracker (project page)"}
    # Send credentials only to Modrinth. Never redirect or retry a write.
    conn = http.client.HTTPSConnection("api.modrinth.com", timeout=30)
    try:
        conn.request("PATCH", path, json.dumps(changes).encode("utf-8"), headers)
        response = conn.getresponse()
        if response.status != 204:
            raise RuntimeError(f"Modrinth project update returned HTTP {response.status}")
    finally:
        conn.close()


def sync(apply=False):
    config = properties(ROOT / "gradle.properties")
    project = config["modrinth_project_id"]
    path = f"/v2/project/{project}"
    desired = page_fields(COPY.read_text(encoding="utf-8"))

    def differences():
        live = request("modrinth", path, public=True)
        if live["id"] != project or live["slug"] != config["archives_base_name"]:
            raise ValueError("Modrinth project ID or slug does not match this repository")
        return {key: value for key, value in desired.items() if live[key] != value}

    changes = differences()
    if changes:
        print(f"Modrinth {project} differs in {', '.join(changes)}")
        if not apply:
            return 1
        update_project(path, changes)
        if differences():
            raise RuntimeError("Public text still differs after the update. Check again before retrying.")
    print(f"Modrinth {project} summary and body match {COPY.name}")
    return 0


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--apply", action="store_true", help="Write only changed fields and verify public text")
    try:
        sys.exit(sync(cli.parse_args().apply))
    except (OSError, http.client.HTTPException, KeyError, ValueError, RuntimeError) as error:
        sys.exit(f"Project page sync failed: {error}")
