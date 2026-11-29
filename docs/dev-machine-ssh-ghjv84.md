# Dev machine (ghjv84) — SSH to Deploy

Deploy LAN IP: **192.168.2.45**, user **bryan**.

## Already on this PC

- `C:\Users\ghjv84\.ssh\config` → `Host deploy`
- `C:\Users\ghjv84\.ssh\id_ed25519_deploy` (+ `.pub`)
- Pubkey line must be in Deploy `C:\Users\bryan\.ssh\authorized_keys` (and admin file if bryan is Administrator)

## Quick test (PowerShell)

```powershell
C:\Users\ghjv84\scripts\sovereign-dev-ssh-test.ps1
```

Success when you see `SSH-2.0-OpenSSH` banner and `ssh deploy` shows `Remote protocol version`.

## After SSH works

```powershell
ssh deploy "cd /d E:\sovereign-ai-repo && git pull"
C:\Users\ghjv84\scripts\sovereign-dev-deploy-ask.ps1 -Question "测试"
```

Serve tunnel (start `serve.cmd` on Deploy first):

```powershell
C:\Users\ghjv84\scripts\sovereign-dev-ssh-tunnel-serve.ps1
```

Browser: http://127.0.0.1:8787

## Deploy side (you fix there)

- `deploy-repair-sshd.ps1`, `deploy-fix-ssh-authorized-keys.ps1`
- Firewall rule for `C:\Windows\System32\OpenSSH\sshd.exe` port 22 Private
- Test: `ssh -v bryan@192.168.2.45` on Deploy (not only 127.0.0.1)