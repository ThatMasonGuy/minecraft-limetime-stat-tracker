"""Compare the public Modrinth listing with the repository, or apply an authorized edit."""

import http.client
import json

from publish import request
from runtime import ROOT, properties
from store_page import COPY, project_token, read_page, run_cli


def update_project(path, changes):
    headers = {"Authorization": project_token("MODRINTH_TOKEN"), "Content-Type": "application/json",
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
    page = read_page()
    desired = {"description": page.summary, "body": page.body}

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
    run_cli(sync, __doc__)
