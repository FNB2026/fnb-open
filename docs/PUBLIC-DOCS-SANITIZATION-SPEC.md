# Public Documentation Sanitization Spec

All public documentation under `fnb-open/docs/` must remain strictly free of private infrastructure details, personal developer machine paths, real user identities, and secret material.

## 1. Mandatory Placeholder Standards

| Category | Forbidden in Public Docs | Required Public Placeholder |
| :--- | :--- | :--- |
| **IPv4 Addresses** | Any RFC 1918 private LAN IP (`192.168.x.x`, `10.x.x.x`, `172.16.x.x–172.31.x.x`) or real public server IP | Loopback `127.0.0.1` for local-only bindings, or RFC 5737 documentation ranges (`192.0.2.10`, `198.51.100.10`, `203.0.113.10`) |
| **Domains & URLs** | Personal domains, private tunnel hostnames, internal NAS/NUC hostnames | `node.example.com`, `api.example.com`, `friends.example.com` |
| **Filesystem Paths** | Personal absolute paths (`/Users/<real-user>/...`, `/Volumes/<disk>/...`, `C:\Users\<real-user>\...`, `/home/<real-user>/...`) | `<repo-root>`, `~`, `/home/<user>/fnb`, `/var/lib/fnb/assets`, `C:\Users\<user>\fnb` |
| **Device & Host Names** | Specific personal hardware models, test phone serials, or personal host nicknames | `home-server`, `compute-host`, `desktop-host`, `mobile-device`, `pocket-node` |
| **Identities & Accounts** | Real names, personal emails, real actor/memory/job IDs | `alice`, `bob`, `alice@example.com`, `actor_example`, `mem_example` |
| **Secrets & Backups** | API keys, bearer tokens, private keys, `.env.<host>` files, `.dump` / `.bak-*` backup filenames | `replace-with-strong-secret`, `replace-with-worker-secret` |

## 2. Automated CI Enforcement

Public documentation hygiene is enforced automatically by `tools/check-public-docs-hygiene.py` (wired into `.github/workflows/repository-hygiene.yml`).

### What the Script Blocks
1. **Private LAN IPv4 literals** (RFC 1918 ranges `10/8`, `172.16/12`, `192.168/16`).
2. **Concrete developer home/volume paths** (`/Users/<name>/`, `/Volumes/<name>/`, `C:\Users\<name>\`, `/home/<name>/` except explicit placeholders `<user>` / `user`).
3. **Secret & credential patterns** (PEM private key headers, real-looking API token prefixes such as `ghp_`, `re_`, `sk-`, `AKIA`, or raw `Authorization: Bearer <token>` literals).
4. **Operational dump/backup artifacts** (`.dump`, `.bak-YYYYMMDD`, `backup-pre-*`).

### Running Locally

```bash
python3 tools/check-public-docs-hygiene.py
```

Contributors can also pass an optional local-only blocklist file (never committed to git) to guard against personal nicknames or hostnames before pushing:

```bash
python3 tools/check-public-docs-hygiene.py --blocklist .local-hygiene-blocklist.txt
```
