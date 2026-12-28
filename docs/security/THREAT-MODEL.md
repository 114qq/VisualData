# Envelope threat model · #70

Design review only. No implementation or security sign-off. See the [proposed format](ENVELOPE-V1-RFC.md).

| Asset or boundary | Assumption and required behavior |
| --- | --- |
| Plain file bytes and optional basename | An observer may copy the card, know the file type and retain it indefinitely. Plain and integrity-only data remain visible. Only successful authenticated decryption may reveal protected bytes or an optional name. |
| Passphrase, key and intermediate buffers | The application, runtime and endpoint must be trustworthy. Prefer short-lived native buffers with reviewed zeroization. Managed strings, OS snapshots, crash dumps and swap can outlive them. Never put secrets in logs, shell arguments, history, configs, analytics, screenshots or clipboard. No persistent unlock. |
| Untrusted cards and headers | A sender can replace, truncate, reorder or replay input. Check image bounds independently, then validate all envelope fields before memory-intensive work. One in-flight unlock per process, explicit action per retry, bounded queues, no repeated automatic attempts. Fail on memory or entropy errors and discard superseded work. |
| Output and UI | Keep data private until full authentication and inner parsing complete. Do not render, index, copy, infer types or create plaintext files during verification. Invalidate previous Save actions immediately. Save to a new user-chosen path with no overwrite and verify final bytes. Treat restored files as untrusted content. |

A copied encrypted card permits offline password guessing. UI rate limits cannot prevent it. Encourage long unique passwords, confirm on creation and warn that loss is permanent. No recovery service is proposed. Keep independent backups. Authenticated encryption protects content and header integrity under the derived key. It does not establish authorship, prevent substitution by another valid card, prove freshness or prevent loss, coercion, malware, keylogging or shoulder surfing.

Visible data include carrier geometry, printed surroundings, mode, profile, lengths, KDF settings, salt and nonce. Existing renderer text, filenames, thumbnail caches, telemetry and image metadata need a privacy audit before any protected output ships. Never print the clear file name, excerpt or plaintext digest on protected artwork. External expectations are necessary to distinguish an attacker-supplied plain replacement from an intended legacy card. No authentication guarantee attaches to a raw card.

Treat pre-authentication structural rejection, unavailable resources and generic authentication failure as separate user states. Do not distinguish bad key from tampered protected data. No partial success. A carrier may correct visual errors independently, while integrity-only merely detects accidental byte changes. Byte equality alone cannot authenticate origin.
