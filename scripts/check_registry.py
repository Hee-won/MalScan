import os
import re
import subprocess
from pathlib import Path
from collections import defaultdict

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)
        output = result.stdout.strip() if result.stdout.strip() else result.stderr.strip()
        return output
    except FileNotFoundError:
        return None

default_registry = run_cmd(["npm", "config", "get", "registry"]) or ""
config_list_raw = run_cmd(["npm", "config", "list"]) or ""
npm_prefix = run_cmd(["npm", "config", "get", "prefix"]) or ""

registries = set()
scoped_registries = dict()
registry_files = defaultdict(list)

# - scope like: @scope:registry = "https://..."
# - plain registry = "https://..."
re_scope = re.compile(r'^(@[^:\s]+:registry)\s*=?\s*["\']?(https?://[^\s"\'#;]+)["\']?', re.IGNORECASE)
re_plain = re.compile(r'^\s*(?:registry|registry\s*=)\s*=?\s*["\']?(https?://[^\s"\'#;]+)["\']?', re.IGNORECASE)
re_keyval = re.compile(r'^([^=]+)=\s*(.+)$')

if default_registry and default_registry.lower() != "undefined":
    registries.add(default_registry.strip())

for line in config_list_raw.splitlines():
    line = line.strip()
    if not line:
        continue
    m_scope = re_scope.search(line)
    if m_scope:
        key = m_scope.group(1).strip()
        url = m_scope.group(2).strip()
        scoped_registries[key] = url
        registries.add(url)
        continue
    m_plain = re_plain.search(line)
    if m_plain:
        url = m_plain.group(1).strip()
        registries.add(url)
        continue

    kv = re_keyval.search(line)
    if kv:
        k = kv.group(1).strip()
        v = kv.group(2).strip().strip('"\'')

        if "registry" in k.lower() and v.startswith("http"):
            if k.startswith("@") and ":" in k:
                scoped_registries[k] = v
            else:
                registries.add(v)

candidates = [
    Path.cwd() / ".npmrc",
    Path.home() / ".npmrc",
    Path("/etc/npmrc")
]

if npm_prefix:
    p = Path(npm_prefix) / "etc" / "npmrc"
    candidates.append(p)

for cfg in candidates:
    try:
        if cfg.exists():
            text = cfg.read_text(encoding="utf-8", errors="ignore")
            for line in text.splitlines():
                line = line.strip()
                if not line or line.startswith(";") or line.startswith("#"):
                    continue
                # scope style: @scope:registry=https://...
                m_scope = re_scope.search(line)
                if m_scope:
                    key = m_scope.group(1).strip()
                    url = m_scope.group(2).strip()
                    scoped_registries[key] = url
                    registries.add(url)
                    registry_files[str(cfg)].append((key, url))
                    continue
                # plain style: registry=https://...
                m_plain = re_plain.search(line)
                if m_plain:
                    url = m_plain.group(1).strip()
                    registries.add(url)
                    registry_files[str(cfg)].append(("registry", url))
                    continue
                # fallback: key=value parsing
                kv = re_keyval.search(line)
                if kv:
                    k = kv.group(1).strip()
                    v = kv.group(2).strip().strip('"\'' )
                    if "registry" in k.lower() and v.startswith("http"):
                        if k.startswith("@") and ":" in k:
                            scoped_registries[k] = v
                            registry_files[str(cfg)].append((k, v))
                        else:
                            registries.add(v)
                            registry_files[str(cfg)].append(("registry", v))
    except PermissionError:
        registry_files[str(cfg)].append(("error", "PermissionError"))

registries_list = sorted(registries)

print("\n\n[REGISTRY INFO]")
print("[+] default_registry =", repr(default_registry))
print("[+] all_registries =", registries_list)
print("[+] scoped_registries =", scoped_registries)
print("[+] registry_files =", dict(registry_files))
print("\n\n")