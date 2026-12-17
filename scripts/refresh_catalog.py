"""Refresh the shared Pixelorama catalog from its plugins' public releases."""

import base64
import json
import math
import os
import re
import subprocess
from itertools import count
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


CATALOG = "extension_repository.md"


def read_file(response):
    return base64.b64decode(response["content"]).decode("utf-8")


def public_api(path):
    headers = {}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
    request = Request(f"https://api.github.com/{path}", headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def latest_package(repo):
    packages = []
    for page in count(1):
        releases = public_api(f"repos/{repo}/releases?per_page=100&page={page}")
        for release in releases:
            if release["draft"] or not release["published_at"]:
                continue
            assets = [
                asset for asset in release["assets"]
                if asset["state"] == "uploaded" and asset["name"].endswith(".pck")
            ]
            if assets:
                packages.append((release, assets))
        if len(releases) < 100:
            break
    if not packages:
        raise SystemExit(f"No published PCK release is available for {repo}.")
    release, assets = max(packages, key=lambda item: (item[0]["published_at"], item[0]["id"]))
    if len(assets) != 1:
        raise SystemExit(f"Expected one PCK in {repo} release {release['tag_name']}.")
    return release, assets[0]


def refresh_entry(line):
    entry = {row[0]: row[1:] for row in json.loads(line)}
    url = urlsplit(entry["download_link"][0])
    path = url.path.strip("/").split("/")
    if url.scheme != "https" or url.netloc != "github.com" or path[2:4] != ["releases", "download"]:
        raise SystemExit(f"Expected a GitHub release asset URL for {entry['name'][0]}.")
    repo = "/".join(path[:2])
    release, asset = latest_package(repo)
    tag = quote(release["tag_name"], safe="")
    name = asset["name"][:-4]
    manifest_path = quote(f"src/Extensions/{name}/extension.json", safe="/")
    manifest = json.loads(read_file(public_api(f"repos/{repo}/contents/{manifest_path}?ref={tag}")))
    version = float(manifest["version"])
    if manifest["name"] != name or not math.isfinite(version):
        raise SystemExit(f"The PCK name and version must match the release manifest for {repo}.")
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise SystemExit(f"GitHub did not provide a SHA-256 for {asset['name']}.")

    description = entry.get("description", [""])[0].removeprefix("Release candidate. ")
    if release["prerelease"]:
        description = "Release candidate. " + description
    entry.update(
        name=[name], version=[version], sha256=[digest[7:]], description=[description],
        download_link=[asset["browser_download_url"]],
    )
    print(f"Checked {name} {release['tag_name']}.")
    return json.dumps([[key, *values] for key, values in entry.items()])


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    endpoint = f"repos/{repo}/contents/{CATALOG}"
    response = subprocess.check_output(["gh", "api", f"{endpoint}?ref=catalog"], text=True)
    catalog = json.loads(response)
    current = read_file(catalog)
    lines = current.splitlines()
    indexes = [index for index, line in enumerate(lines) if line.lstrip().startswith("[")]
    if not indexes:
        print("The shared catalog has no plugin entries to refresh.")
        return

    for index in indexes:
        lines[index] = refresh_entry(lines[index])
    updated = "\n".join(lines) + "\n"
    if current == updated:
        print(f"All {len(indexes)} catalog entries are current.")
        return

    body = {
        "branch": "catalog",
        "sha": catalog["sha"],
        "message": "Refresh the shared Extension Explorer catalog",
        "content": base64.b64encode(updated.encode("utf-8")).decode("ascii"),
    }
    subprocess.run(
        ["gh", "api", endpoint, "--method", "PUT", "--input", "-", "--silent"],
        input=json.dumps(body), text=True, check=True,
    )
    print(f"Refreshed the shared catalog after checking {len(indexes)} plugin entries.")


if __name__ == "__main__":
    main()
