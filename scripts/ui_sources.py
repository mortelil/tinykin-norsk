#!/usr/bin/env python3
"""Kartlegg TMP-tekst mot GameObject, hierarki og I2-komponenter i lokale kopier.

Kjør med prosjektets .venv/bin/python. Resultater skrives kun til local/.
Klassifisering er en prioritering for manuell kontroll, ikke bevis på at
teksten vises uendret under spilling.
"""
import collections
import gc
import json
from pathlib import Path
import re
import struct
import UnityPy

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local"
INPUT = LOCAL / "input"
BUNDLES = INPUT / "StreamingAssets/aa/StandaloneWindows64"


def dump(name, value):
    (LOCAL / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")


def component_info(reader):
    info = {"type": reader.type.name, "path_id": reader.path_id}
    if reader.type.name != "MonoBehaviour":
        return info
    try:
        head = reader.parse_monobehaviour_head()
        script = head.m_Script.read()
        info.update({"class": script.m_ClassName, "namespace": script.m_Namespace,
                     "assembly": script.m_AssemblyName, "enabled": bool(head.m_Enabled)})
        if script.m_ClassName == "Localize":
            tree = reader.read_typetree()
            # I2 versions use different field names, so retain all term-related fields.
            info["terms"] = {k: v for k, v in tree.items()
                             if "term" in k.lower() and isinstance(v, (str, int))}
    except Exception as exc:
        info["error"] = str(exc)[:180]
    return info


def go_info(reader):
    go = reader.read()
    components = []
    transform = None
    for pair in go.m_Component:
        try:
            component = pair.component.deref()
            info = component_info(component)
            components.append(info)
            if component.type.name in ("Transform", "RectTransform"):
                transform = component.read()
        except Exception as exc:
            components.append({"error": str(exc)[:180]})
    return {"name": go.m_Name, "path_id": reader.path_id,
            "asset": reader.assets_file.name, "active_self": bool(go.m_IsActive),
            "components": components}, transform


def hierarchy(go_reader):
    chain, seen = [], set()
    while go_reader is not None and len(chain) < 100:
        key = (go_reader.assets_file.name, go_reader.path_id)
        if key in seen:
            break
        seen.add(key)
        info, transform = go_info(go_reader)
        chain.append(info)
        if transform is None or not transform.m_Father.m_PathID:
            break
        try:
            parent_transform = transform.m_Father.deref()
            go_reader = parent_transform.read().m_GameObject.deref()
        except Exception as exc:
            info["parent_error"] = str(exc)[:180]
            break
    return chain


def normalized(text):
    return " ".join(text.replace("’", "'").casefold().split()).rstrip(" !?")


def text_lookup():
    source = json.loads((LOCAL / "i2-source.json").read_text(encoding="utf-8"))["mSource"]
    indices = [i for i, lang in enumerate(source["mLanguages"]) if lang["Code"] in ("en", "fr")]
    lookup = collections.defaultdict(set)
    for term in source["mTerms"]:
        if term["TermType"] != 0:
            continue
        for index in indices:
            raw = term["Languages"][index] or ""
            # Platform variants may be displayed individually.
            for variant in re.split(r"\[i2s_[^\]]+\]", raw):
                text = normalized(variant)
                if text:
                    lookup[text].add(term["Term"])
    return lookup


def classify(text, chain, terms, matches, controllers):
    plain = re.sub(r"<[^>]*>", "", text).strip()
    if any(t.get("mTerm") or t.get("mTermSecondary") for t in terms):
        return "i2_localize_on_object"
    if not plain or not re.search(r"\w", plain) or re.fullmatch(r"[\d\s.,:/%+\-×xX]+", plain):
        return "numeric_or_empty"
    if re.search(r"\{\d*[^}]*\}|%[sd]|\b(?:Lorem ipsum|Bacon ipsum|New Text|Text \(TMP\)|TextMeshPro|PlaceHolder)\b", plain, re.I):
        return "placeholder_or_dynamic"
    path = "/".join(x["name"] for x in reversed(chain))
    if re.search(r"debug|editor|test|prototype|gizmo|EchelleTxt", path, re.I):
        return "debug_or_editor_candidate"
    if re.search(r"credits|credit|staff", path, re.I):
        return "credits_candidate"
    if matches:
        return "i2_text_match_unconfirmed"
    dynamic = ("InputDisplayUI", "HintedButton", "Settings", "LevelProgress",
               "LevelChallengesUI", "NotificationUI", "Sbirz", "Dialogue",
               "UniqueItem", "Achievement", "Credits", "Race", "LevelInfos",
               "ContextualIcon", "OverheadDialogueUI", "TinykinTextAnimatorPlayer",
               "ConfirmationPopUp", "DemoContent", "VersionDisplay")
    if any(c.get("class", "").startswith(dynamic) for c in controllers):
        return "controller_dynamic_candidate"
    return "review_literal"


def pointer_fields(value, target, path=""):
    if isinstance(value, dict):
        if value.get("m_FileID") == 0 and value.get("m_PathID") == target:
            yield path
        else:
            for key, child in value.items():
                yield from pointer_fields(child, target, f"{path}.{key}")
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from pointer_fields(child, target, f"{path}[{i}]")


def add_direct_references(env, records):
    # Reverse links are useful when the owning controller is a sibling or root
    # rather than an ancestor. Only same-serialized-file pointers are tested.
    targets = [r for r in records if r.get("classification") == "review_literal"]
    patterns = [(r, struct.pack("<iq", 0, r["path_id"])) for r in targets]
    for row in targets:
        row["direct_references"] = []
    if not patterns:
        return
    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        relevant = [(r, pattern) for r, pattern in patterns
                    if r["asset"] == obj.assets_file.name]
        if not relevant:
            continue
        raw = obj.get_raw_data()
        for row, pattern in relevant:
            if pattern not in raw:
                continue
            try:
                fields = list(pointer_fields(obj.read_typetree(), row["path_id"]))
                if fields:
                    row["direct_references"].append({**component_info(obj), "fields": fields})
            except Exception:
                continue
    for row in targets:
        if any(ref.get("class") == "Bootstrap" and
               any(f in (".levelName", ".levelDescription") for f in ref["fields"])
               for ref in row["direct_references"]):
            row["classification"] = "controller_dynamic_candidate"
            row["classification_evidence"] = "Bootstrap refererer direkte til TMP-feltet."


def inspect_bundle(path, rows, lookup):
    env = UnityPy.load(str(path))
    wanted = collections.defaultdict(list)
    for row in rows:
        wanted[row["path_id"]].append(row)
    found = set()
    out = []
    for obj in env.objects:
        if obj.path_id not in wanted or obj.type.name != "MonoBehaviour":
            continue
        try:
            tree = obj.read_typetree()
            text = tree.get("m_text")
            matches = [r for r in wanted[obj.path_id] if r["m_text"] == text]
            if not matches:
                continue
            head = obj.parse_monobehaviour_head()
            chain = hierarchy(head.m_GameObject.deref())
            localizers = [c for c in chain[0]["components"] if c.get("class") == "Localize"]
            term_values = [c.get("terms", {}) for c in localizers]
            controllers = []
            for depth, node in enumerate(chain):
                for comp in node["components"]:
                    # Game scripts on the object or its ancestors may set the text.
                    assembly = comp.get("assembly", "").removesuffix(".dll")
                    if assembly in ("Game", "DLC-Challenges", "Assembly-CSharp", "Assembly-CSharp-firstpass") and comp.get("class") != "Localize":
                        controllers.append({"depth": depth, "object": node["name"], **comp})
            matches_i2 = sorted(lookup.get(normalized(text), ()))
            for row in matches:
                found.add((row["path_id"], row["m_text"]))
                out.append({"file": path.name, "asset": obj.assets_file.name,
                            "path_id": obj.path_id, "text": text,
                            "active_hierarchy": all(n["active_self"] for n in chain),
                            "tmp_enabled": bool(tree.get("m_Enabled", 1)),
                            "localizers": localizers, "localize_terms": term_values,
                            "nearest_game_controller": controllers[0] if controllers else None,
                            "game_controllers": controllers,
                            "i2_text_match_count": len(matches_i2),
                            "i2_text_matches": matches_i2[:30],
                            "hierarchy": chain,
                            "classification": classify(text, chain, term_values, matches_i2, controllers)})
        except Exception as exc:
            out.append({"file": path.name, "path_id": obj.path_id, "error": str(exc)[:200]})
    missing = [{"file": path.name, "path_id": r["path_id"], "text": r["m_text"]}
               for r in rows if (r["path_id"], r["m_text"]) not in found]
    add_direct_references(env, out)
    return out, missing


def main():
    rows = json.loads((LOCAL / "ui.json").read_text(encoding="utf-8"))
    grouped = collections.defaultdict(list)
    for row in rows:
        grouped[row["file"]].append(row)
    result, missing = [], []
    lookup = text_lookup()
    for filename, subset in sorted(grouped.items()):
        path = BUNDLES / filename
        if not path.is_file():
            missing.extend({"file": filename, "path_id": r["path_id"], "text": r["m_text"]} for r in subset)
            continue
        print("Leser", filename, flush=True)
        records, absent = inspect_bundle(path, subset, lookup)
        result.extend(records)
        missing.extend(absent)
        gc.collect()
    source = json.loads((LOCAL / "i2-source.json").read_text(encoding="utf-8"))["mSource"]
    term_ids = {t["Term"] for t in source["mTerms"]}
    missing_terms = set()
    for row in result:
        referenced = {t[k] for t in row.get("localize_terms", [])
                      for k in ("mTerm", "mTermSecondary") if t.get(k)}
        absent = sorted(referenced - term_ids)
        row["missing_i2_terms"] = absent
        missing_terms.update(absent)
    dump("ui-sources.json", result)
    dump("ui-sources-summary.json", {
        "input_rows": len(rows), "records": len(result), "unmatched": missing,
        "classification": dict(collections.Counter(r.get("classification", "error") for r in result)),
        "missing_i2_terms": sorted(missing_terms),
        "errors": [r for r in result if "error" in r],
        "note": "Klassifisering er foreløpig. Kontroll mot runtime kreves for å fastslå dynamisk erstatning."})
    # Preserve full hierarchy separately and provide a concise review list.
    candidates = [{k: r.get(k) for k in ("file", "asset", "path_id", "text", "active_hierarchy",
                   "tmp_enabled", "localize_terms", "nearest_game_controller", "classification",
                   "direct_references")}
                  | {"path": "/".join(n["name"] for n in reversed(r.get("hierarchy", [])))}
                  for r in result if r.get("classification") == "review_literal"]
    dump("ui-literal-candidates.json", candidates)
    print("Skrev", len(result), "poster og", len(candidates), "kandidater")


if __name__ == "__main__":
    main()
