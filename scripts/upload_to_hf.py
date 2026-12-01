#!/usr/bin/env python3
"""Uploads wheels to a Hugging Face repo under v<version>/.

Adapted from sherpa-onnx's hf_commit helper
(scripts/vosk/upload-onnx/generate.py): all files go up in one commit, with a
long wait-and-retry when HF answers 429 (its commit rate limit is 128/hour/
repo and minutes-scale retries cannot bridge that window).

Usage:
    HF_TOKEN=... python3 scripts/upload_to_hf.py --repo csukuangfj/pynini \\
        ./wheelhouse/*.whl

The version directory is read from pynini/__init__.py (v2.1.7/) unless
--version-dir is given.
"""

import argparse
import os
import pathlib
import re
import sys
import time


def get_version():
    init = pathlib.Path(__file__).resolve().parent.parent / "pynini" / "__init__.py"
    for line in init.read_text(encoding="utf8").splitlines():
        if line.startswith("__version__"):
            return re.split(r"[\"']", line)[1]
    raise RuntimeError(f"Unable to find version string in {init}")


def hf_commit(pairs, message, repo):
    """Upload all <local>:<remote> pairs to the HF repo in ONE commit."""
    try:
        from huggingface_hub.errors import HfHubHTTPError
    except ImportError:  # huggingface_hub < 0.23
        from huggingface_hub.utils import HfHubHTTPError
    from huggingface_hub import CommitOperationAdd, HfApi

    operations = []
    for pair in pairs:
        local, remote = pair.split(":", 1)
        operations.append(
            CommitOperationAdd(path_in_repo=remote, path_or_fileobj=local)
        )
    api = HfApi()
    # HF allows only 128 commit creations per hour per repo; when that is
    # used up it answers 429 "retry in about 1 hour" -- so wait it out.
    for attempt in range(12):
        try:
            commit_info = api.create_commit(
                repo_id=repo,
                operations=operations,
                commit_message=message,
                token=os.environ["HF_TOKEN"],
            )
            print(f"{commit_info}: {len(operations)} files in one commit")
            return
        except HfHubHTTPError as e:
            status = getattr(getattr(e, "response", None), "status_code", None)
            if (status != 429 and "429" not in str(e)) or attempt == 11:
                raise
            print(
                f"429 from huggingface (commit rate limit); waiting 300s "
                f"(attempt {attempt + 1}/12)",
                flush=True,
            )
            time.sleep(300)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", default="csukuangfj/pynini", help="HF repo id"
    )
    parser.add_argument(
        "--version-dir",
        default="",
        help="Directory inside the repo (default: v<version> from pynini)",
    )
    parser.add_argument(
        "wheels", nargs="+", help="Wheel files to upload (name: new-name supported)"
    )
    args = parser.parse_args()

    if "HF_TOKEN" not in os.environ:
        sys.exit("HF_TOKEN is not set")

    version_dir = args.version_dir or f"v{get_version()}"
    pairs = []
    for wheel in args.wheels:
        local = wheel.split(":", 1)[0]
        name = os.path.basename(local)
        pairs.append(f"{wheel}:{version_dir}/{name}")
        print(f"  {local} -> {version_dir}/{name}")

    hf_commit(
        pairs,
        message=f"add wheels for pynini {version_dir}",
        repo=args.repo,
    )


if __name__ == "__main__":
    main()
