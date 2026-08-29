#!/usr/bin/env python3
"""GitHub Action entrypoint: record a Technocore contribution from CI."""

import base64
import json
import os
import sys
import tempfile
from pathlib import Path

from technocore_client import Client, Identity
from technocore_client.proofs import create_contribution_proof, verify_contribution_proof

GITHUB_REPO = os.environ.get("GITHUB_REPOSITORY", "")
GITHUB_SHA = os.environ.get("GITHUB_SHA", "")
INPUTS = {k.replace("INPUT_", "").lower(): v for k, v in os.environ.items() if k.startswith("INPUT_")}

def main() -> int:
    if not GITHUB_REPO and not INPUTS.get("artifact_url"):
        print("::error::GITHUB_REPOSITORY or artifact_url input required")
        return 1

    identity_pem_b64 = INPUTS.get("identity_pem", "")
    passphrase = INPUTS.get("passphrase", "")

    if not identity_pem_b64 or not passphrase:
        print("::error::identity_pem and passphrase inputs required")
        return 1

    url = INPUTS.get("artifact_url", f"https://github.com/{GITHUB_REPO}")
    commit = INPUTS.get("commit", GITHUB_SHA)

    if not commit:
        print("::error::commit SHA is required (set GITHUB_SHA or commit input)")
        return 1

    # Decode and write identity temporarily
    pem_bytes = base64.b64decode(identity_pem_b64)
    tmp = Path(tempfile.mkdtemp()) / "identity.pem"
    tmp.write_bytes(pem_bytes)
    tmp.chmod(0o600)

    try:
        identity = Identity.load(str(tmp), passphrase=passphrase, allow_prompt=False)
    except Exception as e:
        print(f"::error::Failed to load identity: {e}")
        return 1

    proof = create_contribution_proof(identity.private_key, url, commit)
    verify_contribution_proof(proof)
    print(f"Proof created for DID: {identity.did}")

    # Post to Technocore
    try:
        client = Client(timeout=30)
        result = client.post_signed_message(identity, "technocore", (
            f"I published a Technocore contribution: {url} commit {commit} — "
            f"via GitHub Actions CI. "
            f"Proof: {url}/blob/{commit}/contribution-proof.json"))
        seq = result["posted"]["seq"]
        print(f"Recorded at Technocore seq: {seq}")
        print(f"::set-output name=seq::{seq}")
        print(f"::set-output name=did::{identity.did}")
    except Exception as e:
        print(f"::error::Failed to post to Technocore: {e}")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())