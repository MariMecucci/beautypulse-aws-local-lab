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
