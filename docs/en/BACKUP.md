# Backup

**English** · [Norsk](../BACKUP.md)

| What | Where |
|---|---|
| Everything that has happened with the first child | `config/familie_oppdrag/historikk.jsonl` |
| Everything that has happened with the other children | `config/familie_oppdrag/historikk-….jsonl`, one file per child |
| What the adults have ticked off | `config/familie_oppdrag/historikk-voksne.jsonl` |
| The chores, rules from older versions and the PIN (as a hash) | `config/.storage/familie_oppdrag` |
| Everything on the family board, except the events | `config/.storage/familie_oppdrag.tavle` |
| Profile photos and the photos for recipes on the board | `config/familie_oppdrag/bilder` |
| Photos shown when nobody is using the board | `familietavla` in the media folder |
| Names, access, notifications and rules | `config/.storage/core.config_entries` |

It is all part of an ordinary Home Assistant backup, if the media folder is included.

## Back to 0.4

Home Assistant cannot load 0.4 after the setup has moved to 0.5. To go back, you must restore a Home Assistant backup from before the update.

## Restoring

1. Restore the backup, or put the files back while Home Assistant is stopped.
2. Start Home Assistant. The balance is worked out again from the history file.
3. A broken line in the history file is skipped, with a warning in the log. The rest is read as usual.

The history files contain the children's chores and messages, and the adults' tasks. Do not put them on the internet, not even in a bug report.
