"""Local Obsidian navigation. Run from any directory; all writes stay in Synced."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "graphify-out"
DB = OUT / "navigation.sqlite"
MANIFEST = OUT / "manifest.json"
TOPS = ("Backend", "DevOps", "Frontend", "Git")
ENV_PY = ROOT / ".tools/graphify/Scripts/python.exe"
if not ENV_PY.exists():
    ENV_PY = ROOT / ".tools/graphify/bin/python"
WIKI = re.compile(r"(?<!!)\[\[([^\]\n]+)\]\]")
BLOCK_ID = re.compile(r"(?:^|\s)\^([A-Za-z0-9-]+)\s*$")
HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LIST = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s+")


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else value.encode("utf-8")).hexdigest()


def natural(value):
    return [(0, int(p)) if p.isdigit() else (1, p.casefold())
            for p in re.split(r"(\d+)", str(value))]


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != data:
        path.write_text(data, encoding="utf-8")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        path.write_text(text, encoding="utf-8")


def corpus():
    return sorted((p for top in TOPS for p in (ROOT / top).rglob("*.md")
                   if p.is_file() and not p.is_symlink()), key=lambda p: natural(p.as_posix()))


def snapshot():
    return {p.relative_to(ROOT).as_posix(): [p.stat().st_size, p.stat().st_mtime_ns]
            for p in corpus()}


def is_stale():
    if not MANIFEST.exists() or not DB.exists():
        return True
    saved = json.loads(MANIFEST.read_text(encoding="utf-8"))
    return saved.get("files") != snapshot() or saved.get("builder_sha256") != sha(Path(__file__).read_bytes())


def wikilink(path, anchor="", alias=None):
    alias = (alias or Path(path).stem).replace("|", " ").replace("]", "")
    return f"[[{path}{'#' + anchor if anchor else ''}|{alias}]]"


def resolve_path(value):
    value = value.replace("\\", "/")
    if value.startswith("Synced/"):
        value = value[7:]
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT) or path.is_symlink():
        raise ValueError("Путь должен вести внутрь Synced")
    if not path.is_file():
        raise ValueError(f"Файл отсутствует: {path}")
    return path


def connect():
    if not DB.exists():
        raise ValueError("Индекс отсутствует. Выполни: python _meta/kb.py build")
    if is_stale():
        print("Внимание: индекс устарел; выполни build перед использованием ссылок.", file=sys.stderr)
    db = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def body_mask(lines):
    """Exclude fenced code, YAML and comments from heading/link detection."""
    result = [True] * len(lines)
    fence = None
    comment = False
    front = bool(lines and lines[0].strip() == "---")
    for i, line in enumerate(lines):
        if front:
            result[i] = False
            if i and line.strip() in ("---", "..."):
                front = False
            continue
        if fence:
            result[i] = False
            if re.match(r"^ {0,3}" + re.escape(fence[0]) + "{" + str(fence[1]) + r",}\s*$", line):
                fence = None
            continue
        match = FENCE.match(line)
        if match:
            fence = (match[1][0], len(match[1]))
            result[i] = False
            continue
        if comment or "<!--" in line or "%%" in line:
            result[i] = False
            if "<!--" in line:
                comment = "-->" not in line.split("<!--", 1)[1]
            elif comment and "-->" in line:
                comment = False
    return result


def heading_title(line):
    match = HEADING.match(line)
    if not match:
        return None
    title = re.sub(r"\s+#+\s*$", "", match[2]).strip()
    title = BLOCK_ID.sub("", title).strip()
    return len(match[1]), title


def logical_blocks(lines, headings):
    """Conservative blank-line blocks; keep complete tables, fences and lists."""
    result = []
    heading_at = {h["line"]: h for h in headings}
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() not in ("---", "..."):
            i += 1
        i += 1
    current_heading = ""
    while i < len(lines):
        line = lines[i]
        if i + 1 in heading_at:
            current_heading = heading_at[i + 1]["title"]
            kind = "heading"
        elif not line.strip() or re.match(r"^\s*(?:---+|\*\*\*+|___+)\s*$", line):
            i += 1
            continue
        elif re.fullmatch(r"\s*\^[A-Za-z0-9-]+\s*", line):
            if result:
                result[-1]["block_id"] = line.strip()[1:]
                result[-1]["id_line"] = i + 1
            i += 1
            continue
        elif FENCE.match(line):
            kind = "code"
        elif line.lstrip().startswith(">"):
            kind = "callout" if "[!" in line else "quote"
        elif LIST.match(line):
            kind = "list"
        elif line.lstrip().startswith("|"):
            kind = "table"
        elif line.strip() == "$$":
            kind = "math"
        elif line.lstrip().startswith(("<!--", "<svg", "%%")):
            kind = "unsupported"
        else:
            kind = "paragraph"
        start = i
        i += 1
        if kind == "code":
            marker = FENCE.match(line)[1]
            while i < len(lines):
                close = re.match(r"^ {0,3}" + re.escape(marker[0]) + "{" + str(len(marker)) + r",}\s*$", lines[i])
                i += 1
                if close:
                    break
        elif kind == "math":
            while i < len(lines):
                close = lines[i].strip() == "$$"
                i += 1
                if close:
                    break
        elif kind != "heading":
            while i < len(lines):
                nxt = lines[i]
                if not nxt.strip():
                    # A loose list remains one Obsidian block across blank lines.
                    j = i + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if kind == "list" and j < len(lines) and (LIST.match(lines[j]) or lines[j].startswith(("    ", "\t"))):
                        i = j
                        continue
                    break
                if i + 1 in heading_at or FENCE.match(nxt) or re.fullmatch(r"\s*\^[A-Za-z0-9-]+\s*", nxt):
                    break
                if re.match(r"^\s*(?:---+|\*\*\*+|___+)\s*$", nxt):
                    break
                if kind == "paragraph" and (LIST.match(nxt) or nxt.lstrip().startswith((">", "|"))):
                    break
                if kind in ("quote", "callout") and not nxt.lstrip().startswith(">"):
                    break
                if kind == "table" and not nxt.lstrip().startswith("|"):
                    break
                i += 1
        text = "\n".join(lines[start:i])
        match = BLOCK_ID.search(lines[i - 1])
        result.append({"line": start + 1, "end_line": i, "heading": current_heading,
                       "kind": kind, "text": text, "block_id": match[1] if match else "",
                       "id_line": i if match else None})
    return result


def parse_note(path, extract_markdown):
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    lines = text.splitlines()
    rel = path.relative_to(ROOT).as_posix()
    canonical = "Synced/" + rel
    extraction = extract_markdown(path)
    if extraction.get("error"):
        raise ValueError(f"Graphify: {rel}: {extraction['error']}")
    headings = []
    for node in extraction["nodes"]:
        if node.get("node_kind") != "heading":
            continue
        number = int(node["source_location"].lstrip("L"))
        parsed = heading_title(lines[number - 1])
        if parsed:
            headings.append({"line": number, "level": parsed[0], "title": parsed[1], "native_id": node["id"]})
    counts = Counter(h["title"] for h in headings)
    for i, h in enumerate(headings):
        h["ambiguous"] = counts[h["title"]] > 1
        h["safe"] = not h["ambiguous"] and not re.search(r"[#|\[\]`*<>]", h["title"])
        h["end_line"] = next((other["line"] - 1 for other in headings[i + 1:]
                              if other["level"] <= h["level"]), len(lines))
        h["link"] = wikilink(canonical, h["title"]) if h["safe"] else None
    links = []
    for i, allowed in enumerate(body_mask(lines)):
        if allowed:
            # Inline code examples do not create real wikilinks.
            prose = re.sub(r"(`+).*?\1", "", lines[i])
            for m in WIKI.finditer(prose):
                links.append({"line": i + 1, "raw": m[1]})
    blocks = logical_blocks(lines, headings)
    mask = body_mask(lines)
    ids = [m[1] for i, line in enumerate(lines) if mask[i] and (m := BLOCK_ID.search(line))]
    return {"path": canonical, "rel": rel, "title": path.stem, "sha256": sha(raw),
            "has_content": bool(text.strip()), "lines": len(lines), "headings": headings,
            "blocks": blocks, "links": links, "ids": ids,
            "extraction": extraction, "size": len(raw), "area": path.parts[len(ROOT.parts)]}


def resolve_wiki(raw, source, by_path, by_name):
    target = unquote(raw.split("|", 1)[0].strip())
    filename, sep, anchor = target.partition("#")
    filename = filename.strip().replace("\\", "/")
    if not filename:
        candidates = [source]
    else:
        if filename.startswith("Synced/"):
            filename = filename[7:]
        if not filename.lower().endswith(".md"):
            filename += ".md"
        direct = by_path.get(filename.casefold())
        relative = by_path.get((Path(source["rel"]).parent / filename).as_posix().casefold())
        candidates = [direct or relative] if direct or relative else by_name.get(Path(filename).name.casefold(), [])
    if len(candidates) != 1:
        return None, anchor, "missing_file" if not candidates else "ambiguous_file"
    note = candidates[0]
    if anchor.startswith("^"):
        count = note["ids"].count(anchor[1:])
    elif anchor:
        count = sum(h["title"] == anchor for h in note["headings"])
    else:
        count = 1
    if count != 1:
        return note, anchor, "missing_anchor" if count == 0 else "ambiguous_anchor"
    return note, anchor, "ok"


def make_database(notes, links):
    temp = OUT / "navigation.next.sqlite"
    temp.unlink(missing_ok=True)
    db = sqlite3.connect(temp)
    db.executescript("""
        CREATE TABLE notes(path TEXT PRIMARY KEY, title TEXT, area TEXT, has_content INT, sha256 TEXT, lines INT, folded TEXT);
        CREATE TABLE headings(path TEXT, line INT, end_line INT, level INT, title TEXT, ambiguous INT, safe INT, link TEXT);
        CREATE TABLE blocks(path TEXT, line INT, end_line INT, kind TEXT, heading TEXT, block_id TEXT, text TEXT);
        CREATE TABLE links(source TEXT, line INT, raw TEXT, target TEXT, anchor TEXT, status TEXT);
        CREATE INDEX headings_path ON headings(path);
        CREATE INDEX blocks_path ON blocks(path);
        CREATE INDEX incoming_links ON links(target);
        CREATE VIRTUAL TABLE search USING fts5(kind UNINDEXED, path UNINDEXED, line UNINDEXED, text, tokenize='unicode61 remove_diacritics 0');
    """)
    for n in notes:
        db.execute("INSERT INTO notes VALUES(?,?,?,?,?,?,?)", (n["path"], n["title"], n["area"], n["has_content"], n["sha256"], n["lines"], n["path"].casefold()))
        for h in n["headings"]:
            db.execute("INSERT INTO headings VALUES(?,?,?,?,?,?,?,?)", (n["path"], h["line"], h["end_line"], h["level"], h["title"], h["ambiguous"], h["safe"], h["link"]))
            db.execute("INSERT INTO search VALUES(?,?,?,?)", ("heading", n["path"], h["line"], h["title"]))
        for b in n["blocks"]:
            db.execute("INSERT INTO blocks VALUES(?,?,?,?,?,?,?)", (n["path"], b["line"], b["end_line"], b["kind"], b["heading"], b["block_id"], b["text"]))
            if b["kind"] != "heading":
                db.execute("INSERT INTO search VALUES(?,?,?,?)", ("block", n["path"], b["line"], b["text"]))
    db.executemany("INSERT INTO links VALUES(?,?,?,?,?,?)", [(x["source"], x["line"], x["raw"], x["target"], x["anchor"], x["status"]) for x in links])
    db.commit()
    db.close()
    os.replace(temp, DB)


def build(force=False):
    started = time.monotonic()
    required = [OUT / name for name in ("graph.json", "graph.html", "GRAPH_REPORT.md", "headings.jsonl")]
    if not force and not is_stale() and all(p.exists() for p in required):
        print("Индекс актуален; повторное извлечение не требуется.")
        return
    try:
        import networkx as nx
        from graphify.extractors.markdown import extract_markdown
        from graphify.cluster import cluster
        from graphify.export import to_json, to_html
    except ImportError:
        if ENV_PY.exists() and Path(sys.executable).resolve() != ENV_PY.resolve():
            result = subprocess.run([str(ENV_PY), "-B", str(Path(__file__)), "build"] + (["--force"] if force else []), cwd=ROOT)
            if result.returncode:
                raise SystemExit(result.returncode)
            return
        raise ValueError("Установи graphifyy в .tools/graphify; см. _meta/README.md")
    OUT.mkdir(parents=True, exist_ok=True)
    cache_path = OUT / "cache/notes.json"
    cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() and not force else {}
    stats = snapshot()
    notes = []
    next_cache = {}
    reused = 0
    builder_hash = sha(Path(__file__).read_bytes())
    for p in corpus():
        rel = p.relative_to(ROOT).as_posix()
        saved = cache.get(rel)
        if saved and saved["stat"] == stats[rel] and saved.get("builder") == builder_hash:
            n = saved["note"]
            reused += 1
        else:
            n = parse_note(p, extract_markdown)
        notes.append(n)
        next_cache[rel] = {"stat": stats[rel], "builder": builder_hash, "note": n}
    by_path = {n["rel"].casefold(): n for n in notes}
    by_name = defaultdict(list)
    for n in notes:
        by_name[Path(n["rel"]).name.casefold()].append(n)
    links = []
    for n in notes:
        for item in n["links"]:
            dest, anchor, status = resolve_wiki(item["raw"], n, by_path, by_name)
            links.append({"source": n["path"], **item, "target": dest["path"] if dest else "", "anchor": anchor, "status": status})
    G = nx.MultiDiGraph()
    page_ids, heading_ids = {}, {}
    for n in notes:
        page = "page:" + sha(n["rel"])[:20]
        page_ids[n["path"]] = page
        G.add_node(page, label=n["title"], node_kind="page", file_type="document", source_file=n["rel"],
                   source_location="L1", has_content=n["has_content"], obsidian_link=wikilink(n["path"]))
        remap = {}
        occurrence = Counter()
        h_by_line = {h["line"]: h for h in n["headings"]}
        for node in n["extraction"]["nodes"]:
            if node.get("node_kind") == "page":
                remap[node["id"]] = page
            elif node.get("node_kind") == "heading":
                line = int(node["source_location"].lstrip("L"))
                h = h_by_line.get(line)
                if not h:
                    continue
                occurrence[h["title"]] += 1
                nid = "heading:" + sha(n["rel"] + "#" + h["title"] + ":" + str(occurrence[h["title"]]))[:24]
                remap[node["id"]] = nid
                G.add_node(nid, **{**node, "label": h["title"], "source_file": n["rel"], "obsidian_link": h["link"], "ambiguous": h["ambiguous"]})
                heading_ids[(n["path"], h["title"])] = nid
        for edge in n["extraction"]["edges"]:
            if edge["relation"] == "contains" and edge["source"] in remap and edge["target"] in remap:
                G.add_edge(remap[edge["source"]], remap[edge["target"]], relation="contains", confidence="EXTRACTED",
                           source_file=n["rel"], source_location=edge["source_location"], weight=1.0)
    folders = {ROOT}
    for n in notes:
        folders.update(p for p in (ROOT / n["rel"]).parents if p == ROOT or p.is_relative_to(ROOT))
    folder_ids = {p: "folder:" + sha(p.relative_to(ROOT).as_posix())[:20] for p in folders}
    for folder in sorted(folders):
        G.add_node(folder_ids[folder], label=folder.name, node_kind="folder", file_type="concept", source_file="",
                   folder_path="Synced" if folder == ROOT else "Synced/" + folder.relative_to(ROOT).as_posix())
        if folder != ROOT:
            G.add_edge(folder_ids[folder.parent], folder_ids[folder], relation="contains", confidence="EXTRACTED", source_file="", weight=1.0)
    siblings = defaultdict(list)
    for n in notes:
        parent = (ROOT / n["rel"]).parent
        siblings[parent].append(n)
        G.add_edge(folder_ids[parent], page_ids[n["path"]], relation="contains", confidence="EXTRACTED", source_file=n["rel"], weight=1.0)
    duplicate_numbers = []
    for parent, group in siblings.items():
        numbered = [(re.match(r"^(\d+)\.", n["title"]), n) for n in group]
        numbered = [(int(m[1]), n) for m, n in numbered if m]
        counts = Counter(num for num, n in numbered)
        for num, count in counts.items():
            if count > 1:
                duplicate_numbers.append({"folder": parent.relative_to(ROOT).as_posix(), "number": num,
                                          "files": [n["path"] for v, n in numbered if v == num]})
        unique = [n for num, n in sorted(numbered, key=lambda x: x[0]) if counts[num] == 1]
        for a, b in zip(unique, unique[1:]):
            G.add_edge(page_ids[a["path"]], page_ids[b["path"]], relation="next", confidence="EXTRACTED", source_file=a["rel"], weight=0.2,
                       evidence="Numeric sibling order; not a prerequisite")
    block_ids = {}
    for n in notes:
        for block in n["blocks"]:
            if not block["block_id"]:
                continue
            nid = "block:" + sha(n["path"] + "#^" + block["block_id"])[:24]
            block_ids[(n["path"], "^" + block["block_id"])] = nid
            excerpt = re.sub(r"\s+", " ", BLOCK_ID.sub("", block["text"]))[:100]
            G.add_node(nid, label=excerpt, node_kind="block", file_type="document", source_file=n["rel"],
                       source_location=f"L{block['line']}", block_id=block["block_id"],
                       obsidian_link=wikilink(n["path"], "^" + block["block_id"], block["heading"] or n["title"]))
            owner = heading_ids.get((n["path"], block["heading"]), page_ids[n["path"]])
            G.add_edge(owner, nid, relation="contains", confidence="EXTRACTED", source_file=n["rel"], weight=1.0)
    for link in links:
        if link["status"] == "ok":
            source = page_ids[link["source"]]
            target = block_ids.get((link["target"], link["anchor"]),
                                   heading_ids.get((link["target"], link["anchor"]), page_ids[link["target"]]))
            G.add_edge(source, target, relation="links_to", confidence="EXTRACTED", source_file=link["source"][7:],
                       source_location=f"L{link['line']}", weight=1.0, anchor=link["anchor"])
    print(f"Graphify: {len(notes)} заметок, {sum(len(n['headings']) for n in notes)} заголовков; из кэша {reused}.", flush=True)
    communities = cluster(G, cache_dir=OUT / "cache")
    labels = {}
    for cid, members in communities.items():
        topics = Counter(" / ".join(G.nodes[x].get("source_file", "").split("/")[:2])
                         for x in members if G.nodes[x].get("source_file"))
        labels[cid] = topics.most_common(1)[0][0] + " · " + str(cid) if topics else "Структура · " + str(cid)
    to_json(G, communities, str(OUT / "graph.json"), force=True, community_labels=labels)
    # Compact UTF-8 avoids repeated escaped Cyrillic and keeps graph queries cheap to load.
    graph_path = OUT / "graph.json"
    graph_data = json.loads(graph_path.read_text(encoding="utf-8"))
    graph_path.write_text(json.dumps(graph_data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    # The visual graph includes every page and folder. Headings stay in the full graph and search index.
    overview = G.subgraph([node for node, attrs in G.nodes(data=True) if attrs.get("node_kind") in ("page", "folder")]).copy()
    for node, attrs in overview.nodes(data=True):
        prefix = "▣ " if attrs.get("node_kind") == "folder" else "● " if attrs.get("has_content") else "○ "
        attrs["label"] = prefix + attrs["label"]
    for link in links:
        if link["status"] == "ok" and link["source"] != link["target"]:
            overview.add_edge(page_ids[link["source"]], page_ids[link["target"]], relation="links_to", confidence="EXTRACTED", source_file=link["source"][7:], weight=1.0)
    visual_groups = defaultdict(list)
    for node, attrs in overview.nodes(data=True):
        rel = attrs.get("source_file") or attrs.get("folder_path", "").removeprefix("Synced/")
        parts = rel.split("/")
        group = "/".join(parts[:2]) if len(parts) > 1 and not parts[1].endswith(".md") else parts[0]
        visual_groups[group or "Synced"].append(node)
    viz_communities = {i: visual_groups[key] for i, key in enumerate(sorted(visual_groups, key=natural))}
    viz_labels = {i: key for i, key in enumerate(sorted(visual_groups, key=natural))}
    to_html(overview, viz_communities, str(OUT / "graph.html"), community_labels=viz_labels, node_limit=10000)
    html = (OUT / "graph.html").read_text(encoding="utf-8")
    vendor = OUT / "vendor/vis-network.min.js"
    if vendor.exists():
        import base64
        expected = "Ux6phic9PEHJ38YtrijhkzyJ8yQlH8i/+buBR8s3mAZOJrP1gwyvAcIYl3GWtpX1"
        if base64.b64encode(hashlib.sha384(vendor.read_bytes()).digest()).decode() != expected:
            raise ValueError("Изменилась локальная библиотека визуализации; восстанови проверенную версию 9.1.6")
        html = re.sub(r'<script src="https://unpkg.com/vis-network@9\.1\.6/standalone/umd/vis-network\.min\.js".*?</script>',
                      '<script src="vendor/vis-network.min.js"></script>', html, count=1, flags=re.S)
    html = re.sub(r"<title>.*?</title>", "<title>База знаний — Graphify</title>", html, count=1)
    html = html.replace('<html lang="en">', '<html lang="ru">', 1)
    html = html.replace("</head>", '<link rel="icon" href="data:,">\n</head>', 1)
    legend = '<div style="position:fixed;bottom:12px;left:12px;z-index:9;padding:10px 14px;border-radius:8px;background:#172033;color:#e5e7eb;font:13px system-ui;pointer-events:none">● Есть текст &nbsp; ○ Пустая тема &nbsp; ▣ Раздел<br><small>Граф: все заметки и папки. Заголовки и фрагменты: поиск через kb.py.</small></div>'
    html = re.sub(r"(<body[^>]*>)", lambda m: m[1] + legend, html, count=1)
    write(OUT / "graph.html", html)
    make_database(notes, links)
    dump(cache_path, next_cache)
    index = [{k: n[k] for k in ("path", "title", "area", "has_content", "sha256", "lines")} for n in notes]
    dump(OUT / "notes.json", index)
    heading_lines = [json.dumps({"path": n["path"], **{k: v for k, v in h.items() if k != "native_id"}}, ensure_ascii=False)
                     for n in notes for h in n["headings"]]
    write(OUT / "headings.jsonl", "\n".join(heading_lines) + "\n")
    issues = [link for link in links if link["status"] != "ok"]
    duplicate_ids = [{"path": n["path"], "id": value, "count": count} for n in notes for value, count in Counter(n["ids"]).items() if count > 1]
    dump(OUT / "link-issues.json", {"links": issues, "duplicate_block_ids": duplicate_ids, "duplicate_numbers": duplicate_numbers})
    counts = {"notes": len(notes), "with_content": sum(n["has_content"] for n in notes), "empty": sum(not n["has_content"] for n in notes),
              "headings": len(heading_lines), "text_blocks": sum(len(n["blocks"]) for n in notes), "anchored_blocks": len(block_ids), "folders": len(folders),
              "nodes": len(G), "edges": G.number_of_edges(), "communities": len(communities), "wikilinks": len(links),
              "link_issues": len(issues), "duplicate_block_ids": len(duplicate_ids), "duplicate_numbers": len(duplicate_numbers)}
    dump(OUT / "stats.json", counts)
    make_maps(notes, counts, issues)
    dump(MANIFEST, {"schema": 1, "built_at": datetime.now(timezone.utc).isoformat(), "builder_sha256": sha(Path(__file__).read_bytes()),
                    "graphify_version": importlib.metadata.version("graphifyy"), "mode": "local Markdown structure; no semantic inference",
                    "corpus": list(TOPS), "files": stats})
    print(json.dumps(counts, ensure_ascii=False))
    print(f"Готово за {time.monotonic() - started:.1f} с. Все производные файлы внутри Synced.")


def make_maps(notes, counts, issues):
    groups = defaultdict(list)
    for n in notes:
        parts = Path(n["rel"]).parts
        group = "/".join(parts[:2]) if len(parts) > 2 else parts[0]
        groups[group].append(n)
    catalogs = defaultdict(list)
    generated_catalogs = []
    for i, (group, group_notes) in enumerate(sorted(groups.items(), key=lambda x: natural(x[0])), 1):
        filename = sha(group)[:12] + ".md"
        generated_catalogs.append(filename)
        path = "Synced/graphify-out/catalog/" + filename
        catalogs[group.split("/")[0]].append((group, path, len(group_notes), sum(n["has_content"] for n in group_notes)))
        rows = [f"# {group}", "", "Автоматический индекс. `Есть текст` не означает, что заметка завершена. Порядок — числовой; названия и пути взяты из файлов.", ""]
        last_parent = None
        for n in group_notes:
            parent = str(Path(n["rel"]).parent).replace("\\", "/")
            if parent != last_parent:
                rows.extend([f"## {parent}", ""])
                last_parent = parent
            rows.append(f"- {'Есть текст' if n['has_content'] else 'Пусто'} · {wikilink(n['path'])} · заголовков: {len(n['headings'])}")
        write(OUT / "catalog" / filename, "\n".join(rows) + "\n")
    ownership = OUT / "catalog-manifest.json"
    if ownership.exists():
        previous = json.loads(ownership.read_text(encoding="utf-8"))
    else:
        previous = [p.name for p in (OUT / "catalog").glob("*.md")
                    if re.fullmatch(r"\d{2}-[a-f0-9]{8}\.md", p.name)
                    and "Автоматический индекс." in p.read_text(encoding="utf-8")]
    for name in set(previous) - set(generated_catalogs):
        stale_catalog = (OUT / "catalog" / name).resolve()
        if stale_catalog.parent == (OUT / "catalog").resolve():
            stale_catalog.unlink(missing_ok=True)
    dump(ownership, generated_catalogs)
    rows = ["# Карта базы знаний", "", "Эта карта построена по реальным файлам, а не по примерам из правил. Не является новым учебным планом.", "",
            f"Заметок: **{counts['notes']}**. Есть текст: **{counts['with_content']}**. Пустых запланированных тем: **{counts['empty']}**. Индексировано заголовков: **{counts['headings']}**.", "",
            "## Как найти материал", "", "1. Выбери направление и открой только подходящий каталог ниже.",
            "2. Используй `python _meta/kb.py find`, `headings` или `text` для поиска файла, заголовка или фрагмента.",
            "3. Читай выбранный фрагмент и получай точную ссылку через `link`; для абзаца используй `--block`.", "",
            "Команды выполняются из `Synced`. Подробности: [[Synced/_meta/README.md|Навигация и обслуживание]].", "",
            "## Направления", "", "| Направление | Заметок | Есть текст | Пусто |", "|---|---:|---:|---:|"]
    for area in TOPS:
        subset = [n for n in notes if n["area"] == area]
        rows.append(f"| {area} | {len(subset)} | {sum(n['has_content'] for n in subset)} | {sum(not n['has_content'] for n in subset)} |")
    rows.extend(["", "```mermaid", "flowchart TD", '    V["Synced: база знаний"] --> D["DevOps: инфраструктура и эксплуатация"]',
                 '    V --> F["Frontend: интерфейсы и браузер"]', '    V --> B["Backend: серверная разработка"]',
                 '    V --> G["Git: совместная работа с кодом"]', "```", "",
                 "1. `Synced` объединяет четыре существующих направления.",
                 "2. Внутри направлений сохранены реальные папки технологий и числовой порядок тем.",
                 "3. Между заметками граф хранит только найденные ссылки; тематическая близость по названию сама по себе не создаёт связь."])
    for area in TOPS:
        rows.extend(["", "## " + area, ""])
        for group, path, total, nonempty in catalogs[area]:
            rows.append(f"- {wikilink(path, alias=group)} — {total} заметок, с текстом {nonempty}.")
    rows.extend(["", "## Служебные материалы", "",
                 "- [[Synced/AGENTS.md|Инструкции агенту]]", "- [[Synced/_meta/NOTES_RULES.md|Полный свод правил]]",
                 "- [[Synced/_meta/Состояние работы.md|Текущая точка продолжения]]",
                 "- [[Synced/graphify-out/GRAPH_REPORT.md|Отчёт о графе и качестве ссылок]]", "",
                 "Интерактивный граф: `Synced/graphify-out/graph.html` (открывается в браузере). Полный машинный граф: `graph.json`; точные заголовки: `headings.jsonl`; поиск: `navigation.sqlite`.", "",
                 "Обновление: `python _meta/kb.py build`. Проверка актуальности без записи: `python _meta/kb.py stale`."])
    write(ROOT / "_meta/Карта базы знаний.md", "\n".join(rows) + "\n")
    report = ["# Отчёт Graphify", "", "Граф построен локальными Markdown extractor, cluster и export из Graphify. Никакая семантическая экстракция внешней моделью не выполнялась.", "",
              "## Охват", "", "| Показатель | Значение |", "|---|---:|"]
    report.extend(f"| {key} | {value} |" for key, value in counts.items())
    report.extend(["", "## Значение связей", "", "- `contains`: папка содержит папку/файл; заметка или раздел содержит заголовок.",
                   "- `next`: порядок соседних файлов по уникальному числовому префиксу. Не означает обязательную предпосылку. Неоднозначные номера отражены в диагностике.",
                   "- `links_to`: реальный wikilink с проверенным целевым файлом и якорем.", "",
                   "Пустые заметки включены как элементы плана. Наличие текста не подтверждает завершённость. Вложения не анализировались; ссылки-примеры внутри fenced code и inline code исключены.", "",
                   "## Точная навигация", "", "Все заголовки и фрагменты доступны через SQLite FTS5. Имеющиеся block ID учтены; новые добавляются адресно командой `link --block`.",
                   "Дубли заголовков и сложные метки помечены в headings.jsonl. Для них нужна ссылка на block ID или проверка отображения в Obsidian.", "",
                   "## Визуализация", "", "graph.html содержит все заметки и папки, без тысяч узлов заголовков. Визуальные группы соответствуют реальным тематическим ветвям. Полный graph.json включает заголовки и размеченные блоки, а также сообщества, найденные алгоритмом Graphify. Эти сообщества не заменяют утверждённую иерархию.", "",
                   "## Существующие проблемы", "", f"Неподтверждённых/неоднозначных wikilinks: {len(issues)}. Полный список с исходными строками: link-issues.json. Исходные заметки автоматически не исправлялись.", ""])
    for kind, number in Counter(x["status"] for x in issues).most_common():
        report.append(f"- `{kind}`: {number}")
    report.extend(["", "Отчёт диагностирует Markdown wikilinks. Внешние URL, Markdown-style links и ссылки на вложения не являются полной областью этой проверки.", ""])
    write(OUT / "GRAPH_REPORT.md", "\n".join(report))


def search(args):
    db = connect()
    if args.command == "find":
        tokens = args.query.casefold().split()
        where = " AND ".join("instr(folded, ?) > 0" for _ in tokens) or "1"
        rows = db.execute(f"SELECT * FROM notes WHERE {where} ORDER BY has_content DESC,path LIMIT ?", tokens + [args.limit])
        for row in rows:
            print(("Текст" if row["has_content"] else "Пусто") + " · " + wikilink(row["path"]))
    else:
        tokens = re.findall(r"\w+", args.query, re.UNICODE)
        query = " AND ".join('"' + token + '"*' for token in tokens)
        if not query:
            raise ValueError("Укажи хотя бы одно слово")
        kind = "heading" if args.command == "headings" else "block"
        rows = db.execute("SELECT path,line,text FROM search WHERE search MATCH ? AND kind=? ORDER BY bm25(search) LIMIT ?", (query, kind, args.limit)).fetchall()
        for row in rows:
            if kind == "heading":
                h = db.execute("SELECT * FROM headings WHERE path=? AND line=?", (row["path"], row["line"])).fetchone()
                link = wikilink(row["path"], h["title"], h["title"]) if h["safe"] else wikilink(row["path"])
                note = " · НУЖЕН BLOCK ID/ПРОВЕРКА" if not h["safe"] else ""
                print(f"{row['path']}:{row['line']} · {h['title']}{note}\n{link}")
            else:
                b = db.execute("SELECT * FROM blocks WHERE path=? AND line=?", (row["path"], row["line"])).fetchone()
                h = db.execute("SELECT * FROM headings WHERE path=? AND title=? AND safe=1", (row["path"], b["heading"])).fetchone()
                link = wikilink(row["path"], "^" + b["block_id"]) if b["block_id"] else h["link"] if h else wikilink(row["path"])
                excerpt = re.sub(r"\s+", " ", row["text"])[:240]
                print(f"{row['path']}:{row['line']}-{b['end_line']} · {b['kind']}\n{excerpt}\n{link}")
    db.close()


def show(args):
    path = "Synced/" + resolve_path(args.path).relative_to(ROOT).as_posix()
    db = connect()
    note = db.execute("SELECT * FROM notes WHERE path=?", (path,)).fetchone()
    if not note:
        raise ValueError("Файл не входит в учебный корпус")
    print(wikilink(path), "·", "есть текст" if note["has_content"] else "пустая тема")
    print("\nЗаголовки:")
    for h in db.execute("SELECT * FROM headings WHERE path=? ORDER BY line", (path,)):
        print(f"L{h['line']}-{h['end_line']} · {h['link'] or h['title'] + ' [неоднозначный/сложный якорь]'}")
    for title, sql in [("Соседние темы", "SELECT path FROM notes WHERE path LIKE ? ORDER BY path"),
                       ("Исходящие ссылки", "SELECT DISTINCT target AS path,status FROM links WHERE source=?"),
                       ("Входящие ссылки", "SELECT DISTINCT source AS path,status FROM links WHERE target=?")]:
        print("\n" + title + ":")
        value = path.rsplit("/", 1)[0] + "/%" if title == "Соседние темы" else path
        result = list(db.execute(sql, (value,)))
        if title == "Соседние темы":
            result = [r for r in result if r["path"].rsplit("/", 1)[0] == path.rsplit("/", 1)[0]]
        for r in sorted(result, key=lambda r: natural(r["path"]))[:args.limit]:
            print(wikilink(r["path"]) if r["path"] else "[не найдено]")
        if len(result) > args.limit:
            print(f"… ещё {len(result) - args.limit}; увеличь --limit")
    db.close()


def link_to(args):
    if is_stale():
        raise ValueError("Индекс устарел. Сначала выполни build: номер строки мог измениться.")
    actual = resolve_path(args.path)
    if not any(actual.is_relative_to(ROOT / top) for top in TOPS):
        raise ValueError("Адресная разметка разрешена только в учебном корпусе")
    path = "Synced/" + actual.relative_to(ROOT).as_posix()
    db = connect()
    n = db.execute("SELECT * FROM notes WHERE path=?", (path,)).fetchone()
    original = actual.read_bytes()
    if not n or sha(original) != n["sha256"]:
        raise ValueError("Содержимое изменилось. Сначала выполни build")
    line = args.line
    if not args.block:
        h = db.execute("SELECT * FROM headings WHERE path=? AND line<=? AND end_line>=? ORDER BY line DESC LIMIT 1", (path, line, line)).fetchone()
        if not h or not h["safe"]:
            raise ValueError("У этого фрагмента нет однозначного простого заголовка; используй --block")
        print(wikilink(path, h["title"], args.alias or h["title"]))
        return
    b = db.execute("SELECT * FROM blocks WHERE path=? AND line<=? AND end_line>=? ORDER BY line DESC LIMIT 1", (path, line, line)).fetchone()
    if not b:
        raise ValueError("Строка не относится к индексируемому блоку")
    if b["block_id"]:
        print(wikilink(path, "^" + b["block_id"], args.alias))
        return
    if b["kind"] == "unsupported":
        raise ValueError("Этот тип блока требует ручной проверки; выбери заголовок или обычный абзац")
    # Stop if an older Obsidian layout already has an ID outside our parsed boundary.
    text = original.decode("utf-8-sig")
    lines = text.splitlines(keepends=True)
    newline = "\r\n" if "\r\n" in text else "\n"
    block_id = "kb-" + sha(path + "\n" + b["text"])[:12]
    existing = set(re.findall(r"\^([A-Za-z0-9-]+)", text))
    base = block_id
    suffix = 2
    while block_id in existing:
        block_id = base + "-" + str(suffix)
        suffix += 1
    end = b["end_line"]
    if b["kind"] in ("paragraph", "heading"):
        lines[end - 1] = lines[end - 1].rstrip("\r\n") + " ^" + block_id + newline
    else:
        lines[end - 1] = lines[end - 1].rstrip("\r\n") + newline
        after_id = newline if end >= len(lines) or lines[end].strip() else ""
        lines.insert(end, newline + "^" + block_id + newline + after_id)
    changed = "".join(lines).encode("utf-8")
    if original.startswith(b"\xef\xbb\xbf"):
        changed = b"\xef\xbb\xbf" + changed
    if actual.read_bytes() != original:
        raise ValueError("Файл изменился во время операции; запись отменена")
    backup = ROOT / ".tools/block-backups" / (sha(original) + ".bin")
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        backup.write_bytes(original)
    actual.write_bytes(changed)
    db.close()
    build()
    print(wikilink(path, "^" + block_id, args.alias))


def check(args):
    if is_stale():
        raise ValueError("Перед проверкой обнови индекс: python _meta/kb.py build")
    db = connect()
    path = "Synced/" + resolve_path(args.path).relative_to(ROOT).as_posix() if args.path else None
    if path and not db.execute("SELECT 1 FROM notes WHERE path=?", (path,)).fetchone():
        raise ValueError("check проверяет только учебные заметки; служебные примеры не входят в корпус")
    query = "SELECT * FROM links WHERE status!='ok'" + (" AND source=?" if path else "")
    issues = list(db.execute(query, (path,) if path else ()))
    for item in issues:
        print(f"{item['source']}:{item['line']} · {item['status']} · {item['raw']}")
    duplicate = json.loads((OUT / "link-issues.json").read_text(encoding="utf-8"))["duplicate_block_ids"]
    duplicate = [x for x in duplicate if not path or x["path"] == path]
    for item in duplicate:
        print("DUPLICATE BLOCK ID", json.dumps(item, ensure_ascii=False))
    print(f"Проблем ссылок: {len(issues)}; дубликатов block ID: {len(duplicate)}.")
    return 1 if issues or duplicate else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("build"); p.add_argument("--force", action="store_true")
    sub.add_parser("stale")
    for command in ("find", "headings", "text"):
        p = sub.add_parser(command); p.add_argument("query"); p.add_argument("--limit", type=int, default=12)
    p = sub.add_parser("show"); p.add_argument("path"); p.add_argument("--limit", type=int, default=30)
    p = sub.add_parser("link"); p.add_argument("path"); p.add_argument("--line", type=int, required=True); p.add_argument("--block", action="store_true"); p.add_argument("--alias")
    p = sub.add_parser("check"); p.add_argument("path", nargs="?")
    args = parser.parse_args()
    if args.command == "build":
        build(args.force)
    elif args.command == "stale":
        stale = is_stale(); print("Индекс устарел" if stale else "Индекс актуален"); return int(stale)
    elif args.command in ("find", "headings", "text"):
        search(args)
    elif args.command == "show":
        show(args)
    elif args.command == "link":
        link_to(args)
    elif args.command == "check":
        return check(args)
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        raise SystemExit(main())
    except (ValueError, sqlite3.Error) as error:
        print("Ошибка:", error, file=sys.stderr)
        raise SystemExit(2)
