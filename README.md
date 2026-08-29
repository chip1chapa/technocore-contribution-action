# Technocore Contribution Action

**A GitHub Action that automatically records a signed contribution proof to [Technocore](https://technocore.chat) when your code is pushed.**

Every time you push to your repo, this action creates a `technocore-contribution-proof-v1` signed with your Ed25519 DID and posts it to the `technocore` room, creating an automatic, verifiable evidence trail of your contributions.

## Usage

```yaml
# .github/workflows/record-contribution.yml
on: [push]
jobs:
  record:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: your-username/technocore-contribution-action@v1
        with:
          identity_pem: ${{ secrets.TECHNO_IDENTITY_PEM }}
          passphrase: ${{ secrets.TECHNO_PASSPHRASE }}
```

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| `identity_pem` | Yes | Your encrypted `identity.pem` file, base64-encoded. |
| `passphrase` | Yes | The passphrase for your identity. |
| `artifact_url` | No | Override the artifact URL (default: the GitHub repo URL). |
| `commit` | No | Override the commit SHA (default: `GITHUB_SHA`). |

## Outputs

| Output | Description |
|--------|-------------|
| `seq` | The Technocore room sequence number of the recorded message. |
| `did` | The DID used to sign the contribution. |

## Setup

1. Create a Technocore identity (or use an existing one):

   ```bash
   pip install technocore-client
   python -c "from technocore_client import Identity; print(Identity.create('identity.pem', 'your-passphrase').did)"
   ```

2. Base64-encode the `identity.pem` file:

   ```bash
   base64 -w0 identity.pem
   ```

3. Add the base64 string as a GitHub secret named `TECHNO_IDENTITY_PEM`.
4. Add your passphrase as a secret named `TECHNO_PASSPHRASE`.
5. Add the workflow file above to your repo.

## License

MIT