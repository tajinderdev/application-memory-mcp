#!/usr/bin/env python3
"""
embed_dual_ui.py — Stage and embed BOTH frontends into one C asset table:
  - graph-ui/dist        -> /           (CBM Lens)
  - graph-ui-legacy/dist -> /workspace/ (DB Schema/ERD, Context Timeline, Orchestrator)

Generates:
  - build/ui-dist/            (staged combined static directory)
  - <output_dir>/embed_*.o    (compiled binary blobs)
  - src/ui/embedded_assets.c  (lookup table + constructor size init)
"""
from __future__ import annotations

import concurrent.futures
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

CONTENT_TYPES = {
    ".html": "text/html",
    ".js": "application/javascript",
    ".mjs": "application/javascript",
    ".wasm": "application/wasm",
    ".css": "text/css",
    ".json": "application/json",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".ttf": "font/ttf",
    ".map": "application/json",
    ".txt": "text/plain",
}


def content_type_for(rel: str) -> str:
    ext = Path(rel).suffix.lower()
    return CONTENT_TYPES.get(ext, "application/octet-stream")


def mangle(rel: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]", "_", rel)


def stage_assets(lens_dist: Path, legacy_dist: Path, staged: Path) -> None:
    if staged.exists():
        shutil.rmtree(staged)
    staged.mkdir(parents=True, exist_ok=True)
    if lens_dist.is_dir():
        shutil.copytree(lens_dist, staged, dirs_exist_ok=True)
    else:
        raise FileNotFoundError(f"CBM Lens dist directory not found: {lens_dist}")
    if legacy_dist.is_dir():
        shutil.copytree(legacy_dist, staged / "workspace", dirs_exist_ok=True)
    else:
        print(f"WARNING: Legacy workspace dist not found ({legacy_dist}); embedding CBM Lens only.")


def compile_asset(args: tuple[Path, str, Path, str, bool, Path]) -> tuple[str, Path]:
    src_file, rel, output_dir, cc, is_linux, staged = args
    mangled = mangle(rel)
    obj = output_dir / f"embed_{mangled}.o"
    hash_file = output_dir / f"embed_{mangled}.sha256"
    data = src_file.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if obj.exists() and hash_file.exists() and hash_file.read_text(encoding="utf-8").strip() == digest:
        return rel, obj
    if is_linux:
        ld = os.environ.get("LD", "ld")
        subprocess.run(
            [ld, "-r", "-b", "binary", "-o", str(obj.resolve()), rel],
            cwd=str(staged),
            check=True,
        )
    else:
        sym = f"_binary_{mangled}"
        c_file = output_dir / f"embed_{mangled}.c"
        lines = [
            f"/* Generated from {rel} */",
            f"const unsigned char {sym}_data[] = {{",
        ]
        chunk_size = 16
        for i in range(0, len(data), chunk_size):
            chunk = data[i : i + chunk_size]
            lines.append("  " + ", ".join(f"0x{b:02x}" for b in chunk) + ",")
        if not data:
            lines.append("  0x00,")
        lines.append("};")
        lines.append(f"const unsigned int {sym}_size = {len(data)}U;")
        c_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
        opt_flag = "-O0" if len(data) > 512 * 1024 else "-O2"
        subprocess.run([cc, "-c", opt_flag, "-o", str(obj), str(c_file)], check=True)
        c_file.unlink(missing_ok=True)
    hash_file.write_text(digest, encoding="utf-8")
    return rel, obj


def main() -> int:
    lens_dist = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("graph-ui/dist")
    legacy_dist = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("graph-ui-legacy/dist")
    output_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("build/c/embedded")
    staged = Path("build/ui-dist")

    stage_assets(lens_dist, legacy_dist, staged)

    if not output_dir.exists():
        output_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale embed_*.o files no longer present in staged dist
    expected_objs = {f"embed_{mangle(p.relative_to(staged).as_posix())}.o" for p in staged.rglob("*") if p.is_file()}
    for old_obj in output_dir.glob("embed_*.o"):
        if old_obj.name not in expected_objs:
            old_obj.unlink(missing_ok=True)
            old_obj.with_suffix(".sha256").unlink(missing_ok=True)

    is_linux = platform.system() == "Linux"
    cc = os.environ.get("CC", "gcc" if os.name == "nt" else "cc")

    files = sorted(p for p in staged.rglob("*") if p.is_file())
    if not files:
        print("Error: no files staged to embed", file=sys.stderr)
        return 1

    print(f"Embedding {len(files)} files from {staged} using {'ld' if is_linux else cc}...")
    tasks = [
        (p, p.relative_to(staged).as_posix(), output_dir, cc, is_linux, staged)
        for p in files
    ]
    max_workers = min(8, os.cpu_count() or 4)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        results = list(pool.map(compile_asset, tasks))

    assets_c = Path("src/ui/embedded_assets.c")
    out = [
        "/*",
        " * embedded_assets.c — Generated file mapping URL paths to embedded bytes.",
        " * DO NOT EDIT — regenerated by scripts/embed_dual_ui.py",
        " */",
        '#include "ui/embedded_assets.h"',
        "#include <string.h>",
        "",
    ]

    for rel, _ in results:
        sym = f"_binary_{mangle(rel)}"
        if is_linux:
            out.append(f"extern const unsigned char {sym}_start[];")
            out.append(f"extern const unsigned char {sym}_end[];")
        else:
            out.append(f"extern const unsigned char {sym}_data[];")
            out.append(f"extern const unsigned int {sym}_size;")

    out.append("")
    out.append("cbm_embedded_file_t CBM_EMBEDDED_FILES[] = {")
    for rel, _ in results:
        sym = f"_binary_{mangle(rel)}"
        ct = content_type_for(rel)
        url_path = f"/{rel}"
        ptr = f"{sym}_start" if is_linux else f"{sym}_data"
        out.append(f'    {{"{url_path}", {ptr}, 0, "{ct}"}},')
    out.append("};")
    out.append(f"const int CBM_EMBEDDED_FILE_COUNT = {len(results)};")
    out.append("")
    out.append("static void __attribute__((constructor)) init_embedded_sizes(void) {")
    out.append("    cbm_embedded_file_t *files = CBM_EMBEDDED_FILES;")
    for idx, (rel, _) in enumerate(results):
        sym = f"_binary_{mangle(rel)}"
        if is_linux:
            out.append(f"    files[{idx}].size = (unsigned int)({sym}_end - {sym}_start);")
        else:
            out.append(f"    files[{idx}].size = {sym}_size;")
    out.append("}")
    out.append("")
    out.append("const cbm_embedded_file_t *cbm_embedded_lookup(const char *path) {")
    out.append("    for (int i = 0; i < CBM_EMBEDDED_FILE_COUNT; i++) {")
    out.append("        if (strcmp(CBM_EMBEDDED_FILES[i].path, path) == 0) {")
    out.append("            return &CBM_EMBEDDED_FILES[i];")
    out.append("        }")
    out.append("    }")
    out.append("    return NULL;")
    out.append("}")
    out.append("")

    assets_c.write_text("\n".join(out), encoding="utf-8")
    print(f"Generated {assets_c} with {len(results)} embedded files in {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
