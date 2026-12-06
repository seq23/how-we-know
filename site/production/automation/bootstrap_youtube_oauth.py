#!/usr/bin/env python3
"""One-time local OAuth bootstrap. Writes an owner-only (0600) token JSON; never commit it."""
import argparse
import json
import os
from pathlib import Path

SCOPE = ['https://www.googleapis.com/auth/youtube.upload']


def write_owner_only_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        json.dump(payload, fh, indent=2)
        fh.write('\n')
    os.chmod(path, 0o600)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--client-secrets', required=True)
    ap.add_argument('--output', default='youtube-token.json')
    args = ap.parse_args()

    from google_auth_oauthlib.flow import InstalledAppFlow

    flow = InstalledAppFlow.from_client_secrets_file(args.client_secrets, SCOPE)
    creds = flow.run_local_server(port=0, access_type='offline', prompt='consent')
    # Do not duplicate client_secret out of --client-secrets into the token file;
    # upload_youtube.py merges client_secret from --client-secrets or YOUTUBE_CLIENT_SECRET.
    payload = {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'scopes': list(creds.scopes or SCOPE),
    }
    write_owner_only_json(Path(args.output), payload)
    print(f'Wrote {args.output} (mode 0600). Keep client_secret in --client-secrets; do not commit it.')


if __name__ == '__main__':
    main()
