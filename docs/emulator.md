# Official AWS Emulator — Windows

Use the [official Docker setup](https://docs.aws.amazon.com/emulator/latest/userguide/getting-started-docker.html) and [SDK configuration guide](https://docs.aws.amazon.com/emulator/latest/userguide/point-sdk-to-emulator.html). Docker must already be installed and running. The Dockerfile targets x86_64; for Arm, adapt the RPM package as documented by AWS.

From the repository root in PowerShell:

```powershell
docker build -f emulator/Dockerfile -t beautypulse-emulator .
New-Item -ItemType Directory -Force "$env:USERPROFILE\.aws\emulator"
docker run --rm --memory=2g --memory-swap=2g -p "127.0.0.1:9297:9297" -v "$env:USERPROFILE\.aws\emulator:/home/emulator/.aws/emulator" beautypulse-emulator -p 9297 --telemetry off
```

Keep that terminal open. In another terminal at the repository root:
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:AWS_ENDPOINT_URL = "https://127.0.0.1:9297"
.\.venv\Scripts\python.exe -m beautypulse.pipeline --emulator
```

The adapter requires local credentials and CA files created by the emulator. It does not use real AWS credentials or default SDK credential discovery. Do not disable TLS verification. Stopping the emulator removes its in-memory resources. Record the installed release and validate the actual API operations before claiming integration works. The Dockerfile uses AWS's latest LTS package until a tested version can be pinned.

## Acceptance test (issues #1 and #2)

From the repository root, with the container still running and the endpoint variable set:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m beautypulse.pipeline --emulator
.\.venv\Scripts\python.exe -m beautypulse.verify
.\.venv\Scripts\python.exe -m beautypulse.pipeline --emulator
.\.venv\Scripts\python.exe -m beautypulse.verify
```

Expected (not measured against the emulator yet): 5 objects, 6 input records, 4 accepted, 2 rejected, 42930 BRL cents. Both runs must have the same content-derived run ID. The verifier checks exact S3 keys and payloads, the local STS account and the DynamoDB SUCCESS record. Unit tests use mocks; they are not evidence of emulator fidelity.

Record the Windows/Docker/emulator versions, both verifier summaries, and CI link in issues #1 and #2. Do not post credential files, access keys, certificates, real data or environment dumps. Stop the container with Ctrl+C only after verification; its state is ephemeral.
