# JARVIS V8 / V9 Compatibility Audit

Audited against the current `main` branch source on 2026-12-01. This is a source review, not a claim that the user's live VM or PC was tested.

## Confirmed implementation risks

1. `core/router.py` uses `subprocess.Popen(program, shell=True)` in the generic `run_program` fallback. This passes user-controlled text to a shell and creates command-injection risk. Replace it with a structured action model and shell-free process invocation; do not pass raw AI output to this function.
2. `core/intent_policy.py` contains confirmation classification helpers, but the inspected router does not call them before dispatching actions. Confirmation policy is therefore not an effective enforcement boundary in this router.
3. `core/ai.py` stores conversation history only in the in-memory `self.history` list. It is capped at 20 messages and is lost when the process exits. Durable conversation storage is not implemented in this class.
4. `voice/recognition.py` calls Google's online speech-recognition service. Voice transcription is therefore not guaranteed to work offline.
5. `voice/speech.py` uses the local machine's pyttsx3 engine. A headless Ubuntu VM does not automatically provide the Windows client's audio devices or voices.
6. `core/universal_executor.py` is Windows-specific (`Get-StartApps`, PowerShell, and `os.startfile`) and cannot be treated as a portable Ubuntu VM executor.
7. The current updater manifest is version 7.1.8 and lists Windows-oriented files. It is not a VM deployment manifest and must not be applied blindly to Ubuntu.
8. The inspected source tree does not establish a tested VM daemon, systemd unit, authenticated VM API, durable shared memory database, or safe migration system.

## Required remediation before competition release

- Separate Windows client actions from Ubuntu VM server actions.
- Introduce typed actions and policy enforcement before any execution.
- Remove shell=True from generic execution.
- Persist conversation and memory data in a VM-owned database with schema migrations and backups.
- Add offline speech recognition as an optional local engine; retain an online provider only as a selectable fallback.
- Keep text-to-speech on the client that owns the speaker.
- Add authenticated health/heartbeat, reconnect logic, and systemd startup.
- Add automated tests for command classification, approval gates, persistence across restart, VM disconnection, and updater rollback.

## Data safety

Never overwrite or delete existing V8 data during this work. Never commit user memory, transcripts, recordings, credentials, API tokens, or private configuration to GitHub.
