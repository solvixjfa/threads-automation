#!/usr/bin/env bash
set -e

python3 - << 'PY'
import os, re, glob

env_vars = set()
for py_file in glob.glob("backend/**/*.py", recursive=True):
    with open(py_file, "r", errors="ignore") as f:
        txt = f.read()
    for m in re.findall(r'os\.(?:getenv|environ\.get)\(\s*["\']([A-Z0-9_]+)["\']', txt):
        env_vars.add(m)

tables = set()
for sql_file in glob.glob("supabase/migrations/*.sql"):
    with open(sql_file, "r", errors="ignore") as f:
        txt = f.read()
    for m in re.findall(r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?threads\.([a-z0-9_]+)', txt, re.IGNORECASE):
        tables.add(f"threads.{m.lower()}")

for py_file in glob.glob("backend/**/*.py", recursive=True):
    with open(py_file, "r", errors="ignore") as f:
        txt = f.read()
    for m in re.findall(r'\.(?:table|from_)\(\s*["\']([a-z0-9_]+)["\']\s*\)', txt):
        tables.add(f"threads.{m}")

rpcs = set()
for py_file in glob.glob("backend/**/*.py", recursive=True):
    with open(py_file, "r", errors="ignore") as f:
        txt = f.read()
    for m in re.findall(r'\.rpc\(\s*["\']([a-z0-9_]+)["\']', txt):
        rpcs.add(f"threads.{m}()")

prefixes = {}
if os.path.exists("backend/main.py"):
    with open("backend/main.py", "r", errors="ignore") as f:
        main_txt = f.read()
    for mod, pref in re.findall(r'include_router\(\s*([a-z0-9_]+)\.router\s*,\s*prefix\s*=\s*["\']([^"\']+)["\']', main_txt):
        prefixes[f"{mod}.py"] = pref

routes = []
for py_file in sorted(glob.glob("backend/app/api/v1/*.py")):
    fname = os.path.basename(py_file)
    pref = prefixes.get(fname, "/api/v1")
    with open(py_file, "r", errors="ignore") as f:
        txt = f.read()
    for method, path in re.findall(r'@router\.(get|post|put|patch|delete)\(\s*["\']([^"\']*)["\']', txt):
        full_path = f"{pref}{path}".replace("//", "/")
        routes.append(f"- `{method.upper():6s}` `{full_path}` — `{fname}`")

auto_lines = [
    "# ARCHITECTURE_AUTO.md — Auto-Generated Codebase Fact Sheet",
    "",
    "> Dihasilkan otomatis dari kode sumber aktual (`backend/`, `frontend/`, `landing/`, `supabase/`). Jangan diedit manual; jalankan `./audit.sh` untuk memperbarui.",
    "",
    "## 1. Backend Environment Variables",
]
for e in sorted(env_vars):
    auto_lines.append(f"- `{e}`")

auto_lines.extend(["", "## 2. Database Tables (`schema: threads`)"])
for t in sorted(tables):
    auto_lines.append(f"- `{t}`")

auto_lines.extend(["", "## 3. Database RPC Functions (`schema: threads`)"])
for r in sorted(rpcs):
    auto_lines.append(f"- `{r}`")

auto_lines.extend(["", "## 4. Full Backend API Endpoints"])
auto_lines.extend(routes)

with open("ARCHITECTURE_AUTO.md", "w") as f:
    f.write("\n".join(auto_lines) + "\n")

print("ARCHITECTURE_AUTO.md refreshed successfully.")
PY
