# #57 · Launch and drain barriers

OpenAI Codex · Windows 10 build 19045, Godot 4.6.3 stable, Python 3.10.11. [Base b2918b5](https://github.com/114qq/VisualData/commit/b2918b555e150fe5508fa0c45c80b0a2c3a058df). Fixed sample bytes and the packaged binary card. No production changes, seeds or physical experiments. Status `executed-with-artifacts`, independent review pending.

- `_cancel_launcher_then_create` gates A inside the launcher with a semaphore. Cancel A before PID delivery, start B, release A. The test requires A's real PID and private directory to disappear and exactly one preview and Save for B's empty payload.
- `_read_during_create_drain` holds termination of a real child waiting on a pipe, using an injected stop hook. Read must verify the seven-byte sample through the real bridge while the cancelled Create is still being polled. After release the child and workspace must disappear with the Read generation, save availability, exact bytes and label unchanged.
- [Log](background_create.txt) · [Digests](manifest.json). The cancellation interval includes the deliberate barrier. The drain test separately reports release to cleanup. The frame interval covers Read while the barrier is held. The lifecycle timings are single observations. Existing fault and cancellation tests remain in the suite.

```powershell
& $godot --headless --path godot/VDCodePrompt --quit-after 8500 --script res://tests/test_background_create.gd
```

Exit 0 with the success marker and no engine error. See #61 for exact-head CI and the #62 handoff.
