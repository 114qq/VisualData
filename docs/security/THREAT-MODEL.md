# Envelope threat model · #70

Design review only. No implementation or security sign-off. See the [proposed format](ENVELOPE-V1-RFC.md).

| Asset or boundary | Assumption and required behavior |
| --- | --- |
| Plain file bytes and optional basename | An observer may copy the card, know the file type and retain it indefinitely. Plain and integrity-check data remain visible. Only successful authenticated decryption may reveal protected bytes or an optional name. |
| Passphrase, key and intermediate buffers | The application, runtime and endpoint must be trustworthy. Prefer short-lived native buffers with reviewed zeroization. Managed strings, OS snapshots, crash dumps and swap can outlive them. Never put secrets in logs, shell arguments, history, configs, analytics, screenshots or clipboard. No persistent unlock. |
| Untrusted cards and headers | A sender can replace, truncate, reorder or replay input. Check image bounds independently, then validate all envelope fields before memory-intensive work. One in-flight unlock per process, explicit action per retry, bounded queues, no repeated automatic attempts. Fail on memory or entropy errors and discard superseded work. |
| Output and UI | Keep data private until full authentication and inner parsing complete. Do not render, index, copy, infer types or create plaintext files during verification. Invalidate previous Save actions immediately. Save to a new user-chosen path with no overwrite and verify final bytes. Treat restored files as untrusted content. |

A copied encrypted card permits offline password guessing. UI rate limits cannot prevent it. Encourage long unique passwords, confirm on creation and warn that loss is permanent. No recovery service is proposed. Keep independent backups. Authenticated encryption protects content and header integrity under the derived key. It does not establish authorship, prevent substitution by another valid card, prove freshness or prevent loss, coercion, malware, keylogging or shoulder surfing.

Visible data include carrier geometry, printed surroundings, mode, profile, lengths, KDF settings, salt and nonce. Existing renderer text, filenames, thumbnail caches, telemetry and image metadata need a privacy audit before any protected output ships. Never print the clear file name, excerpt or plaintext digest on protected artwork. External expectations are necessary to distinguish an attacker-supplied plain replacement from an intended legacy card. No authentication guarantee attaches to a raw card.

Treat pre-authentication structural rejection, unavailable resources and generic authentication failure as separate user states. Do not distinguish bad key from tampered protected data. No partial success. A carrier may correct visual errors independently, while integrity-check merely detects accidental byte changes. Byte equality alone cannot authenticate origin.

## Data flow and residual plaintext

For an encrypted card, the codec can receive only the completed envelope. No passphrase, key or private file content in bridge arguments, environment, temporary inputs, JSON, logs or diagnostics. The separate native service or browser worker owns private buffers and may return content only under the current authorized generation. Revoke queued access before closing or replacing a card. Do not silently copy a decrypted result to the clipboard.

The [existing Save job](https://github.com/114qq/VisualData/blob/fa44ce8316ee954cc0f99f0afa8074fa4bb3e13e/godot/VDCodePrompt/scripts/desktop_save_job.gd) stages snapshot.bin in a workspace. Passing decrypted bytes to it unchanged would create an extra plaintext copy. Block that path for protected data. Review a dedicated publisher that writes only after explicit destination selection, uses exclusive creation, owner-restricted staging at the destination only when necessary, verifies bytes and refuses overwrite. On uncertain completion, show a destination check warning and preserve the original. Minimize staging lifetime, clean owned leftovers on failures and review crash recovery. Do not log payload, name or user paths. Include interrupted writes, permission failures and cleanup denial in acceptance.

Deletion cannot guarantee secure erasure on SSDs or journaled filesystems, in snapshots, caches, swap or crash dumps. Warn that an explicitly saved plaintext file is outside envelope protection. Clearing the interface cannot retract a completed clipboard write or external save. No secure-delete claim.
