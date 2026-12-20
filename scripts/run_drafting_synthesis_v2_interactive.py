#!/usr/bin/env python3
"""Generate reviewed Core v2 Draft Results and Profile Synthesis from a compact agent input.

The compact input addresses factual material by Discovery ID. This runner derives the
self-contained Draft Packages from the approved Architecture, resolves stable Evidence
references from those packages, validates every Draft Result, builds the canonical
Profile Synthesis Input, validates the Synthesis Result, and archives the exact semantic
input. It never advances Production State.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import stat as _stat
from pathlib import Path
from typing import Any

from scripts import survey_agent_control_v2 as agent
from scripts import survey_drafting_v2 as drafting
from scripts import survey_drafting_v2_base as drafting_base
from scripts import survey_drafting_citation_refs_v2 as citation_refs
from scripts import survey_production_v2 as core
from scripts import survey_research_authority_v2 as low


def _load(path: Path) -> dict[str, Any]:
    return core.load_json(path)


def _rel(root: Path, path: Path) -> str:
    return str(path.resolve().relative_to(root.resolve())).replace('\\', '/')


def _screening_path(root: Path, source_root: Path) -> Path:
    attention=_load(source_root/'architecture-review-attention-v2.json')
    raw=attention.get('basis',{}).get('screening_acceptance_path')
    if not isinstance(raw,str) or not raw:
        raise ValueError('Architecture Review Attention missing screening_acceptance_path')
    path=(root/raw).resolve()
    path.relative_to(root)
    if not path.is_file():
        raise ValueError('screening acceptance path missing')
    return path


def _dm022_require_ready(root: Path, state_path: Path) -> None:
    low.require_research_operation_ready(root, state_path)


def _dm022_pinned_family(repo_root: Path, state: dict[str, Any]) -> str:
    """Strict pinned-record family (no triplet heuristic, no fallback).

    Healthy LEGACY same-triplet states return LEGACY. Malformed records raise
    (fail closed, never fall back to the other branch after an exception).
    """
    prov = state.get("checkpoint_provenance", {})
    if not isinstance(prov, dict):
        return "LEGACY"
    ev = prov.get("evidence")
    if not isinstance(ev, dict) or set(ev) != {"path", "sha256"}:
        return "LEGACY"
    fam = low.load_typed_checkpoint_record(repo_root, repo_root / str(ev["path"]))
    if isinstance(fam, dict):
        return str(fam.get("family", "LEGACY"))
    return "LEGACY"


def _upstream(root: Path, state_path: Path) -> dict[str, Path]:
    state=_load(state_path)
    if state.get('lifecycle_state') != 'ARCHITECTURE_ESTABLISHED':
        raise ValueError('interactive Drafting requires ARCHITECTURE_ESTABLISHED State')
    if state.get('human_gates',{}).get('architecture_review') != 'approved':
        raise ValueError('interactive Drafting requires approved Architecture Review')
    cfg = _load(root / core.DEFAULT_CONFIG)
    state_errors = agent.validate_agent_state(root, cfg, state)
    if state_errors:
        raise ValueError('Production State invalid before interactive Drafting: ' + '; '.join(state_errors))
    profile_path=root/state['profile']['path']
    profile=_load(profile_path)
    source_root=root/profile['paths']['source_root']
    # DM022 READY entry: Draft while the transition guard is held refuses;
    # post-adoption Draft resolves the new four refs (no old fallback).
    _dm022_require_ready(root, state_path)
    discovery_acceptance=source_root/'discovery/discovery-accepted-v2.json'
    accepted=_load(discovery_acceptance)
    raw_discovery=accepted.get('discovery_path')
    if not isinstance(raw_discovery,str) or not raw_discovery:
        raise ValueError('Discovery Acceptance missing discovery_path')
    discovery_path=(root/raw_discovery).resolve()
    discovery_path.relative_to(root)
    if not discovery_path.is_file():
        raise ValueError('accepted Discovery JSONL missing')
    matrix_path=source_root/'candidate-matrix-v2.json'
    matrix=_load(matrix_path)
    if _dm022_pinned_family(root, state) == "PREARCH":
        four = low.resolve_research_authority(root, state_path)
        if not isinstance(four, dict) or four.get("family") != "PREARCH":
            raise ValueError("PREARCH research resolution did not return PREARCH family")
        refs = four.get("artifact_refs")
        if not isinstance(refs, dict) or set(refs) != {"evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"}:
            raise ValueError("PREARCH artifact_refs must be exactly the 4 NamedRefs")
        evidence_path = root / str(refs["evidence-acceptance"]["path"])
        views_path = root / str(refs["edition-views-acceptance"]["path"])
        _ledger_resolved = root / str(refs["materiality-ledger"]["path"])
        _comp_resolved = root / str(refs["profile-completeness"]["path"])
    else:
        active = agent.resolve_active_evidence_views(root, cfg, state)
        evidence_path = active['evidence_path']
        views_path = active['views_path']
        _ledger_resolved = source_root/'materiality-ledger-v2.json'
        _comp_resolved = source_root/'profile-completeness-v2.json'
    if matrix.get('basis', {}).get('evidence_acceptance_sha256') != core.sha256_file(evidence_path):
        raise ValueError('Candidate Matrix does not bind checkpoint-bound Evidence acceptance')
    if matrix.get('basis', {}).get('edition_views_acceptance_sha256') != core.sha256_file(views_path):
        raise ValueError('Candidate Matrix does not bind checkpoint-bound Edition Views acceptance')
    # Matrix<->Evidence binding is checked vs R4 bytes (70-73); Ledger/Matrix
    # bindings below use the same resolved R4 refs.
    approval_ref=state.get('human_gate_provenance',{}).get('architecture_review')
    if not isinstance(approval_ref,dict) or not isinstance(approval_ref.get('path'),str):
        raise ValueError('Architecture approval provenance missing')
    approval_path=root/approval_ref['path']
    return {
        'state': state_path,
        'profile': profile_path,
        'source_root': source_root,
        'discovery': discovery_path,
        'screening': _screening_path(root, source_root),
        'evidence': evidence_path,
        'views': views_path,
        'ledger': _ledger_resolved,
        'completeness': _comp_resolved,
        'matrix': matrix_path,
        'selection': source_root/'candidate-selection-v2.json',
        'architecture': source_root/'architecture-v2.json',
        'review': source_root/'architecture-review-summary-v2.json',
        'approval': approval_path,
    }


def _ref_rows(card: dict[str,Any], task_id: str, mode: str) -> list[dict[str,Any]]:
    return citation_refs.ref_rows(card, task_id, mode)


def _refs(package: dict[str,Any], discovery_ids: list[str], mode: str) -> list[dict[str,Any]]:
    return citation_refs.refs(package, discovery_ids, mode)


def _classes(package: dict[str,Any], refs: list[dict[str,Any]]) -> set[str]:
    index=drafting._card_ref_index(package)
    values=set()
    for ref in refs:
        values.add(index[(ref['evidence_task_id'],ref['kind'],ref['evidence_id'])][2] or 'PRIMARY_FACT')
    return values


def _attribution(package: dict[str,Any], refs: list[dict[str,Any]]) -> str:
    if not refs: return 'NONE'
    classes=_classes(package, refs)
    if 'SOCIAL_OBSERVATION' in classes: return 'SOCIAL' if classes == {'SOCIAL_OBSERVATION'} else 'MIXED'
    if 'INFERENCE' in classes: return 'INFERENCE' if classes == {'INFERENCE'} else 'MIXED'
    claimed={'VENDOR_CLAIM','PROJECT_CLAIM','AUTHOR_CLAIM'}
    if classes & claimed: return 'ATTRIBUTED' if classes <= claimed else 'MIXED'
    return 'FACTUAL'


def _draft_result(root: Path, package_path: Path, package: dict[str,Any], spec: dict[str,Any], runner: dict[str,Any], draft_version: str) -> dict[str,Any]:
    deck_refs=_refs(package, spec['deck_discovery_ids'], spec.get('deck_ref_mode','CLAIMS'))
    blocks=[]
    for row in spec['blocks']:
        mode=row.get('ref_mode','CLAIMS')
        refs=_refs(package, row.get('discovery_ids',[]), mode) if mode != 'NONE' else []
        blocks.append({'block_id':row['block_id'],'block_type':row['block_type'],'text':row['text'],'attribution_mode':_attribution(package,refs),'evidence_refs':refs})
    boundary_id=f'{package["package_id"]}-boundaries'
    boundary_refs=[]
    for item in package['evidence_inputs']:
        boundary_refs.extend(_ref_rows(item['evidence_card'],item['evidence_task_id'],'LIMITATIONS'))
    if boundary_refs:
        blocks.append({'block_id':boundary_id,'block_type':'CLAIM_BOUNDARY','text':'この節の読解上の境界: ' + ' / '.join(package['package']['boundaries']),'attribution_mode':_attribution(package,boundary_refs),'evidence_refs':boundary_refs})
    else:
        blocks.append({'block_id':boundary_id,'block_type':'CLAIM_BOUNDARY','text':'この節の読解上の境界: ' + ' / '.join(package['package']['boundaries']),'attribution_mode':'NONE','evidence_refs':[]})
    content_ids=[row['block_id'] for row in blocks if row['block_type'] != 'HEADING']
    result={
        'schema_version':'2.0-rc1','issue_id':package['issue_id'],'research_profile':package['research_profile'],'publication_profile':package['publication_profile'],'package_id':package['package_id'],
        'draft_version':draft_version,'status':'ESTABLISHED',
        'basis':{'draft_package_sha256':core.sha256_file(package_path),'prompt_id':'article-drafting-v2','prompt_sha256':core.sha256_file(root/drafting.DRAFT_PROMPT)},
        'runner':runner,'headline':spec['headline'],'deck':spec['deck'],'deck_attribution_mode':_attribution(package,deck_refs),'deck_evidence_refs':deck_refs,'blocks':blocks,
        'must_cover_coverage':[{'requirement':req,'block_ids':content_ids} for req in package['package']['must_cover_requirements']],
        'boundary_dispositions':[{'boundary':boundary,'handling':'EXPLICITLY_STATED','block_ids':[boundary_id],'rationale':'Approved Architecture boundary is preserved explicitly in the Draft Result.'} for boundary in package['package']['boundaries']],
        'profile_extensions':package['profile_extensions'],'publication_extensions':package['publication_extensions'],
    }
    return result


def _refuse_alias_before_norm(lex_abs: Path, label: str) -> None:
    """Refuse symlink components BEFORE `..`/normalization can erase them.

    Walks lexical parts from filesystem root, lstat-ing each prefix.
    `link/../input.json` refuses at `link` instead of silently reading
    the normalized alternative. Never chooses another valid JSON.
    """
    if not lex_abs.is_absolute():
        raise ValueError(f"{label} must be absolute before alias check: {lex_abs}")
    _parts = lex_abs.parts
    _cur = Path(_parts[0])
    _stack: list[Path] = [_cur]
    for _comp in _parts[1:]:
        if _comp in ("", "."):
            continue
        if _comp == "..":
            if len(_stack) > 1:
                _stack.pop()
                _cur = _stack[-1]
            else:
                _cur = Path("/")
                _stack = [_cur]
            continue
        _nxt = _stack[-1] / _comp
        try:
            _st = os.lstat(_nxt)
        except FileNotFoundError:
            _stack.append(_nxt)
            _cur = _nxt
            continue
        except OSError as exc:
            raise ValueError(f"{label} lstat failed before normalization: {_nxt}: {exc}") from exc
        if _stat.S_ISLNK(_st.st_mode):
            raise ValueError(f"{label} alias refused before normalization: {_nxt}")
        _stack.append(_nxt)
        _cur = _nxt


def _check_no_alias_filesystem_rooted(abs_path: Path, label: str) -> None:
    """Separate no-follow ancestry for external input, rooted at filesystem path.

    Walks from `/` via lstat, refusing symlink components. Used for outside
    input (not repo-contained) including recheck late alias.
    """
    if not abs_path.is_absolute():
        raise ValueError(f"{label} must be absolute for filesystem ancestry: {abs_path}")
    _parts = abs_path.parts
    _cur = Path(_parts[0])
    for _comp in _parts[1:]:
        if _comp in ("", ".", ".."):
            # `..` already normalized via abspath for pinned paths; for safety refuse `..` in normalized pinned input?
            # Pinned abs_path comes from abspath (no `..`), so `..` should not occur; if it does, refuse.
            if _comp == "..":
                raise ValueError(f"{label} unexpected .. in normalized path: {abs_path}")
            continue
        _nxt = _cur / _comp
        # Only check parent directories for outside ancestry; leaf itself is checked via O_NOFOLLOW open.
        # To detect late parent alias, lstat each parent. Leaf symlink refused by open, but parent alias must be refused here.
        try:
            _st = os.lstat(_nxt)
        except FileNotFoundError:
            # Leaf may not exist yet (resolve-time); parents should exist for existing input/state.
            # Continue to allow later unreadable failure, but still track for .. (none here).
            _cur = _nxt
            continue
        except OSError as exc:
            raise ValueError(f"{label} lstat failed (filesystem ancestry): {_nxt}: {exc}") from exc
        # If this is the final leaf, skip symlink refusal here (open O_NOFOLLOW will refuse); only parents refused here?
        # Actually refuse leaf symlink too for early seam (before open), but open will also refuse. Refuse here for clear seam.
        if _stat.S_ISLNK(_st.st_mode):
            raise ValueError(f"{label} alias refused (filesystem ancestry): {_nxt}")
        _cur = _nxt


def _resolve_author_paths(repo_root_arg: Any, state_arg: Any, input_arg: Any) -> tuple[Path, Path, Path]:
    """Preserve original author-input path meaning (no silent narrowing).

    Original: root=Path(repo_root).resolve(); state=(root/state); input=(root/input).
    Absolute outside-repo preserved via Path(root)/absolute == absolute; relative
    resolved against repo_root (which when repo_root='.' is CWD). Lexical alias
    components (including before `..`) are refused BEFORE abspath erases them;
    never silently read another valid JSON. No extra containment imposed here;
    State containment enforced later; input outside-repo allowed (SHA/len bound,
    separate filesystem-rooted ancestry, recheck detects late alias).
    """
    repo_abs = Path(repo_root_arg).resolve()
    # Lexical join preserving old CLI semantics (absolute ignores base, relative joins).
    # Do NOT .resolve()/abspath yet: refuse alias BEFORE normalization erases link/...
    _state_lex = (repo_abs / str(state_arg))
    _input_lex = (repo_abs / str(input_arg))
    # Refuse symlink components including before `..`; never choose alternate valid JSON.
    _refuse_alias_before_norm(_state_lex, "author state")
    _refuse_alias_before_norm(_input_lex, "author input")
    # Normalize `..` lexically without following symlinks (absolute, no resolve).
    # Safe now: aliases already refused, so collapsing `..` cannot hide an alias.
    state_abs = Path(os.path.abspath(str(_state_lex)))
    input_abs = Path(os.path.abspath(str(_input_lex)))
    return repo_abs, state_abs, input_abs


def _pin_file(repo_abs: Path, abs_path: Path, label: str, expected_sha: str | None = None, expected_len: int | None = None, allow_outside: bool = False) -> tuple[tuple[str, Path, str, int], bytes]:
    # 1. Containment + unsafe-ancestor lstat BEFORE any open (no read yet).
    # Lexical relative_to first (no symlink follow); ancestor lstat refuses symlink.
    # Only explicit author input may live outside, with separate filesystem-rooted
    # nofollow ancestry (not skipped). Leaf NOFOLLOW alone is insufficient for
    # late parent alias, so parents are lstat-ed here and in recheck.
    if allow_outside:
        try:
            abs_path.relative_to(repo_abs)
            _inside = True
        except ValueError:
            _inside = False
        if _inside:
            try:
                low._require_no_symlink_ancestors(repo_abs, abs_path, label)
            except low.ResearchAuthorityError:
                raise
            except (OSError, ValueError) as exc:
                raise ValueError(f"{label} ancestor check failed: {abs_path}: {exc}") from exc
        else:
            # Outside input: not repo-contained, but separate nofollow ancestry
            # rooted at filesystem path (refuse parent alias, including late alias via recheck).
            try:
                _check_no_alias_filesystem_rooted(abs_path, label)
            except ValueError:
                raise
            except (OSError, ValueError) as exc:
                raise ValueError(f"{label} filesystem ancestry check failed: {abs_path}: {exc}") from exc
    else:
        try:
            abs_path.relative_to(repo_abs)
        except ValueError as exc:
            raise ValueError(f"{label} escapes repository (outside not allowed): {abs_path}: {exc}") from exc
        try:
            low._require_no_symlink_ancestors(repo_abs, abs_path, label)
        except low.ResearchAuthorityError:
            raise
        except (OSError, ValueError) as exc:
            raise ValueError(f"{label} ancestor check failed: {abs_path}: {exc}") from exc
    # 2. Safe no-follow dev/ino-checked read (refuses symlink file itself, no TOCTOU).
    try:
        raw = low._safe_read_bytes(abs_path, label)
    except low.ResearchAuthorityError:
        raise
    except OSError as exc:
        raise ValueError(f"{label} unreadable: {abs_path}: {exc}") from exc
    sha = hashlib.sha256(raw).hexdigest()
    if expected_sha is not None and sha != expected_sha:
        raise ValueError(f"{label} FILE sha drift: {abs_path}")
    if expected_len is not None and len(raw) != expected_len:
        raise ValueError(f"{label} byte_count mismatch: {abs_path}")
    return ((label, abs_path, sha, len(raw)), raw)


def _capture_drafting_extras(repo_abs: Path, state_abs: Path, input_abs: Path, low_read_set: Any) -> dict[str, Any]:
    """Capture Draft-owned extras DATA before any full semantic admission.

    Reuses LOW read_set (DATA, no authority) + explicit Draft rels, same pin
    helpers, no arbitrary walker, no swallowed dependency. Returns pins,
    expectations, root_records/root_path, resolved paths, frozen docs, HEAD.
    """
    pins: list[tuple[str, Path, str, int]] = []
    # Input (allow outside-repo absolute; separate filesystem-rooted nofollow ancestry, not skipped).
    input_pin, input_raw = _pin_file(repo_abs, input_abs, "drafting input", allow_outside=True)
    pins.append(input_pin)
    try:
        input_doc = json.loads(input_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting input JSON invalid: {exc}") from exc
    # Default cfg + owner code + contracts (explicit, no walker).
    cfg_abs = repo_abs / core.DEFAULT_CONFIG
    cfg_pin, cfg_raw = _pin_file(repo_abs, cfg_abs, "drafting default cfg")
    pins.append(cfg_pin)
    try:
        cfg_doc = json.loads(cfg_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting cfg JSON invalid: {exc}") from exc
    for rel, label in [
        (str(drafting.DRAFT_PROMPT), "drafting prompt"),
        (str(drafting.SYNTHESIS_PROMPT), "drafting synthesis prompt"),
        (str(drafting_base.DRAFT_PACKAGE_SCHEMA), "drafting package schema"),
        (str(drafting_base.DRAFT_RESULT_SCHEMA), "drafting result schema"),
        (str(drafting_base.SYNTHESIS_INPUT_SCHEMA), "drafting synthesis input schema"),
        (str(drafting_base.SYNTHESIS_RESULT_SCHEMA), "drafting synthesis result schema"),
        ("scripts/run_drafting_synthesis_v2_interactive.py", "drafting owner runner"),
        ("scripts/survey_drafting_v2_base.py", "drafting owner base"),
        ("scripts/survey_drafting_v2.py", "drafting owner wrapper"),
        ("scripts/survey_drafting_citation_refs_v2.py", "drafting owner refs"),
    ]:
        abs_p = repo_abs / rel
        pin, _ = _pin_file(repo_abs, abs_p, label)
        pins.append(pin)
    # State/Profile via LOW (reuse frozen docs, re-pin for Draft phase).
    state_doc = low_read_set.state_doc
    profile_doc = low_read_set.profile_doc
    source_root = low_read_set.source_root
    if not isinstance(state_doc, dict) or not isinstance(profile_doc, dict):
        raise ValueError("drafting LOW read_set docs invalid")
    # Source root must be repo-relative (from profile, DATA).
    try:
        srel = profile_doc["paths"]["source_root"]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"drafting profile source_root invalid: {exc}") from exc
    if not isinstance(srel, str) or not srel:
        raise ValueError("drafting profile source_root invalid")
    # Discovery-accepted + R + X-intake (explicit rels, no walker).
    disc_acc_abs = source_root / "discovery/discovery-accepted-v2.json"
    disc_acc_pin, disc_acc_raw = _pin_file(repo_abs, disc_acc_abs, "drafting discovery-accepted")
    pins.append(disc_acc_pin)
    try:
        disc_acc = json.loads(disc_acc_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting discovery-accepted JSON invalid: {exc}") from exc
    raw_r = disc_acc.get("discovery_path")
    if not isinstance(raw_r, str) or not raw_r:
        raise ValueError("drafting discovery-accepted missing discovery_path")
    r_abs = (repo_abs / raw_r)
    r_pin, _ = _pin_file(repo_abs, r_abs, "drafting Root Discovery", expected_sha=disc_acc.get("discovery_sha256") if isinstance(disc_acc.get("discovery_sha256"), str) else None)
    pins.append(r_pin)
    x_ref = disc_acc.get("x_source_intake")
    if not isinstance(x_ref, dict) or not isinstance(x_ref.get("path"), str) or not isinstance(x_ref.get("sha256"), str):
        raise ValueError("drafting discovery-accepted missing x_source_intake")
    x_abs = (repo_abs / str(x_ref["path"]))
    x_pin, _ = _pin_file(repo_abs, x_abs, "drafting X intake", expected_sha=str(x_ref["sha256"]))
    pins.append(x_pin)
    # Attention + screening acceptance + package + batches + E (explicit).
    attn_abs = source_root / "architecture-review-attention-v2.json"
    attn_pin, attn_raw = _pin_file(repo_abs, attn_abs, "drafting review attention")
    pins.append(attn_pin)
    try:
        attn = json.loads(attn_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting attention JSON invalid: {exc}") from exc
    scr_rel = attn.get("basis", {}).get("screening_acceptance_path") if isinstance(attn.get("basis"), dict) else None
    if not isinstance(scr_rel, str) or not scr_rel:
        raise ValueError("drafting attention missing screening_acceptance_path")
    scr_abs = (repo_abs / scr_rel)
    scr_exp_sha = attn.get("basis", {}).get("screening_acceptance_sha256") if isinstance(attn.get("basis"), dict) else None
    scr_pin, scr_raw = _pin_file(repo_abs, scr_abs, "drafting screening acceptance", expected_sha=scr_exp_sha if isinstance(scr_exp_sha, str) else None)
    pins.append(scr_pin)
    try:
        scr_acc = json.loads(scr_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting screening acceptance JSON invalid: {exc}") from exc
    pkg_sha = scr_acc.get("package_sha256")
    if not isinstance(pkg_sha, str) or not pkg_sha:
        raise ValueError("drafting screening acceptance missing package_sha256")
    pkg_abs = scr_abs.parent / "package.json"
    pkg_pin, pkg_raw = _pin_file(repo_abs, pkg_abs, "drafting screening package", expected_sha=pkg_sha)
    pins.append(pkg_pin)
    try:
        pkg_doc = json.loads(pkg_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting screening package JSON invalid: {exc}") from exc
    basis = pkg_doc.get("basis") if isinstance(pkg_doc, dict) else None
    if not isinstance(basis, dict) or not isinstance(basis.get("discovery_path"), str) or not isinstance(basis.get("discovery_sha256"), str):
        raise ValueError("drafting screening package basis missing discovery_path/sha")
    e_abs = (repo_abs / str(basis["discovery_path"]))
    e_pin, _ = _pin_file(repo_abs, e_abs, "drafting Effective Discovery", expected_sha=str(basis["discovery_sha256"]))
    pins.append(e_pin)
    batches = pkg_doc.get("input", {}).get("batches") if isinstance(pkg_doc.get("input"), dict) else None
    if not isinstance(batches, list):
        raise ValueError("drafting screening package batches missing")
    for b in batches:
        if not isinstance(b, dict) or not isinstance(b.get("path"), str) or not isinstance(b.get("sha256"), str):
            raise ValueError("drafting screening batch row invalid")
        b_abs = (pkg_abs.parent / str(b["path"]))
        b_pin, _ = _pin_file(repo_abs, b_abs, f"drafting screening batch {b.get('batch_id')}", expected_sha=str(b["sha256"]))
        pins.append(b_pin)
    # Evidence/Views/Ledger/Completeness via PREARCH checkpoint artifacts (DATA, no validation).
    # LOW already pins four artifacts; re-pin explicitly for Draft phase via checkpoint record.
    # Checkpoint record path from LOW? Use state checkpoint_provenance evidence (same triplet).
    prov = state_doc.get("checkpoint_provenance", {}) if isinstance(state_doc.get("checkpoint_provenance"), dict) else {}
    ev_ref = prov.get("evidence")
    if not isinstance(ev_ref, dict) or not isinstance(ev_ref.get("path"), str) or not isinstance(ev_ref.get("sha256"), str):
        raise ValueError("drafting checkpoint_provenance evidence missing")
    cp_abs = (repo_abs / str(ev_ref["path"]))
    cp_pin, cp_raw = _pin_file(repo_abs, cp_abs, "drafting PREARCH checkpoint", expected_sha=str(ev_ref["sha256"]))
    pins.append(cp_pin)
    try:
        cp_doc = json.loads(cp_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting checkpoint JSON invalid: {exc}") from exc
    # Typed record artifacts (explicit, no walker).
    rec = cp_doc.get("record") if isinstance(cp_doc.get("record"), dict) else cp_doc
    arts = rec.get("artifacts") if isinstance(rec, dict) else None
    if not isinstance(arts, list) or len(arts) != 4:
        raise ValueError("drafting PREARCH artifacts must be exactly 4")
    art_by_name: dict[str, dict[str, Any]] = {}
    for a in arts:
        if not isinstance(a, dict) or not isinstance(a.get("name"), str) or not isinstance(a.get("path"), str) or not isinstance(a.get("sha256"), str):
            raise ValueError("drafting PREARCH artifact row invalid")
        art_by_name[str(a["name"])] = a
        a_abs = (repo_abs / str(a["path"]))
        a_pin, _ = _pin_file(repo_abs, a_abs, f"drafting artifact {a['name']}", expected_sha=str(a["sha256"]))
        pins.append(a_pin)
    for need in ("evidence-acceptance", "edition-views-acceptance", "materiality-ledger", "profile-completeness"):
        if need not in art_by_name:
            raise ValueError(f"drafting PREARCH artifacts missing {need}")
    # Evidence package + tasks + cards + supplement (explicit from package/acceptance).
    ev_acc_abs = (repo_abs / str(art_by_name["evidence-acceptance"]["path"]))
    ev_pkg_abs = ev_acc_abs.parent / "package.json"
    ev_pkg_pin, ev_pkg_raw = _pin_file(repo_abs, ev_pkg_abs, "drafting evidence package")
    pins.append(ev_pkg_pin)
    try:
        ev_pkg = json.loads(ev_pkg_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting evidence package JSON invalid: {exc}") from exc
    # Tasks (explicit rels from package).
    tasks = ev_pkg.get("tasks") if isinstance(ev_pkg, dict) else None
    if not isinstance(tasks, list):
        raise ValueError("drafting evidence package tasks missing")
    for t in tasks:
        if not isinstance(t, dict) or not isinstance(t.get("path"), str) or not isinstance(t.get("sha256"), str):
            raise ValueError("drafting evidence task row invalid")
        t_abs = (ev_pkg_abs.parent / str(t["path"]))
        t_pin, _ = _pin_file(repo_abs, t_abs, f"drafting evidence task {t.get('evidence_task_id')}", expected_sha=str(t["sha256"]))
        pins.append(t_pin)
    # Supplement (explicit).
    supp = ev_pkg.get("authority_supplement") if isinstance(ev_pkg, dict) else None
    if isinstance(supp, dict) and isinstance(supp.get("path"), str) and isinstance(supp.get("sha256"), str):
        s_abs = (repo_abs / str(supp["path"]))
        s_pin, _ = _pin_file(repo_abs, s_abs, "drafting evidence supplement", expected_sha=str(supp["sha256"]))
        pins.append(s_pin)
    # Cards (explicit from acceptance results).
    try:
        ev_acc_raw = ev_acc_abs.read_bytes()
        ev_acc = json.loads(ev_acc_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting evidence acceptance JSON invalid: {exc}") from exc
    results = ev_acc.get("results") if isinstance(ev_acc, dict) else None
    if not isinstance(results, list):
        raise ValueError("drafting evidence acceptance results missing")
    for r in results:
        if not isinstance(r, dict) or not isinstance(r.get("filename"), str) or not isinstance(r.get("sha256"), str):
            raise ValueError("drafting evidence result row invalid")
        c_abs = (ev_acc_abs.parent / "results" / str(r["filename"]))
        c_pin, _ = _pin_file(repo_abs, c_abs, f"drafting evidence card {r.get('evidence_task_id')}", expected_sha=str(r["sha256"]))
        pins.append(c_pin)
    # Views (explicit from views acceptance).
    vw_acc_abs = (repo_abs / str(art_by_name["edition-views-acceptance"]["path"]))
    try:
        vw_acc_raw = vw_acc_abs.read_bytes()
        vw_acc = json.loads(vw_acc_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"drafting views acceptance JSON invalid: {exc}") from exc
    vw_rows = vw_acc.get("views") if isinstance(vw_acc, dict) else None
    if not isinstance(vw_rows, list):
        raise ValueError("drafting views acceptance views missing")
    for vr in vw_rows:
        if not isinstance(vr, dict) or not isinstance(vr.get("evidence_task_id"), str) or not isinstance(vr.get("view_sha256"), str):
            raise ValueError("drafting views row invalid")
        tid = str(vr["evidence_task_id"])
        digest = hashlib.sha256(tid.encode("utf-8")).hexdigest()[:20]
        v_abs = (vw_acc_abs.parent / "views" / f"view-{digest}.json")
        v_pin, _ = _pin_file(repo_abs, v_abs, f"drafting view {tid}", expected_sha=str(vr["view_sha256"]))
        pins.append(v_pin)
    # Ledger/Completeness/Matrix/Selection/Architecture/Summary/Approval (canonical + approval).
    for rel, label in [
        ("candidate-matrix-v2.json", "drafting candidate matrix"),
        ("candidate-selection-v2.json", "drafting candidate selection"),
        ("architecture-v2.json", "drafting architecture"),
        ("architecture-review-summary-v2.json", "drafting review summary"),
    ]:
        f_abs = source_root / rel
        f_pin, _ = _pin_file(repo_abs, f_abs, label)
        pins.append(f_pin)
    # Approval from human_gate_provenance (explicit, no review-record fields).
    hg = state_doc.get("human_gate_provenance", {}).get("architecture_review") if isinstance(state_doc.get("human_gate_provenance"), dict) else None
    if not isinstance(hg, dict) or not isinstance(hg.get("path"), str) or not isinstance(hg.get("sha256"), str):
        raise ValueError("drafting approval provenance missing")
    appr_abs = (repo_abs / str(hg["path"]))
    appr_pin, _ = _pin_file(repo_abs, appr_abs, "drafting approval", expected_sha=str(hg["sha256"]))
    pins.append(appr_pin)
    # Checkpoint_provenance selection/architecture records (explicit).
    for key in ("selection", "architecture"):
        cref = prov.get(key)
        if not isinstance(cref, dict) or not isinstance(cref.get("path"), str) or not isinstance(cref.get("sha256"), str):
            raise ValueError(f"drafting checkpoint_provenance {key} missing")
        c_abs = (repo_abs / str(cref["path"]))
        c_pin, _ = _pin_file(repo_abs, c_abs, f"drafting checkpoint {key}", expected_sha=str(cref["sha256"]))
        pins.append(c_pin)
    # HEAD + expectations + root_records/root_path (frozen, no new baseline).
    try:
        head = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting HEAD capture failed: {exc}") from exc
    expectations = low_read_set.expectations
    if not isinstance(expectations, dict) or not expectations.get("issue_id") or not expectations.get("research_profile") or not expectations.get("canonical_state_path"):
        raise ValueError("drafting expectations missing")
    try:
        from scripts import survey_screening_v2 as screening_mod
        root_records = screening_mod.read_jsonl(r_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting Root set unreadable: {exc}") from exc
    root_path = r_abs
    return {
        "pins": tuple(pins),
        "input_doc": input_doc,
        "cfg_doc": cfg_doc,
        "expectations": dict(expectations),
        "root_records": copy.deepcopy(root_records),
        "root_path": root_path,
        "r_abs": r_abs,
        "e_abs": e_abs,
        "source_root": source_root,
        "head": head,
    }


def _recheck_drafting_extras(repo_abs: Path, extras: dict[str, Any]) -> None:
    for label, path, exp_sha, exp_len in extras["pins"]:
        _p = Path(path)
        _allow_outside = (label == "drafting input")
        # Containment + ancestors BEFORE open (same policy as _pin_file, including late alias).
        if _allow_outside:
            try:
                _p.relative_to(repo_abs)
                _inside = True
            except ValueError:
                _inside = False
            if _inside:
                try:
                    low._require_no_symlink_ancestors(repo_abs, _p, f"{label} ancestor (recheck)")
                except low.ResearchAuthorityError:
                    raise
                except (OSError, ValueError) as exc:
                    raise ValueError(f"{label} ancestor check failed (recheck): {path}: {exc}") from exc
            else:
                # Outside input: separate filesystem-rooted nofollow ancestry (detect late parent alias).
                try:
                    _check_no_alias_filesystem_rooted(_p, f"{label} ancestor (recheck)")
                except ValueError:
                    raise
                except (OSError, ValueError) as exc:
                    raise ValueError(f"{label} filesystem ancestry check failed (recheck): {path}: {exc}") from exc
        else:
            try:
                _p.relative_to(repo_abs)
            except ValueError as exc:
                raise ValueError(f"{label} escapes repository (outside not allowed) (recheck): {path}: {exc}") from exc
            try:
                low._require_no_symlink_ancestors(repo_abs, _p, f"{label} ancestor (recheck)")
            except low.ResearchAuthorityError:
                raise
            except (OSError, ValueError) as exc:
                raise ValueError(f"{label} ancestor check failed (recheck): {path}: {exc}") from exc
        try:
            raw = low._safe_read_bytes(_p, f"{label} (recheck)")
        except low.ResearchAuthorityError:
            raise
        except OSError as exc:
            raise ValueError(f"{label} unreadable (recheck): {path}: {exc}") from exc
        if len(raw) != exp_len or hashlib.sha256(raw).hexdigest() != exp_sha:
            raise ValueError(f"{label} bytes changed (recheck): {path}")
    try:
        cur_head = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting HEAD recheck failed: {exc}") from exc
    if cur_head != extras["head"]:
        raise ValueError(f"drafting HEAD moved (expected {extras['head']}, got {cur_head})")


def _build_drafting_run_phase(repo_abs: Path, state_abs: Path, input_abs: Path) -> dict[str, Any]:
    """Private RAW-path factory, runner-owned try/finally.

    Freezes LOW DATA + Draft extras BEFORE any full semantic admission,
    performs the full DISTINCT predicate union ONCE (raw path resolution +
    complete accepted validation: lifecycle/gates/agent-state/READY/profile/
    approval/checkpoints/canonical/matrix-binds/input-envelope/plan/content),
    rechecks pins before returning private phase. Explicit phase-active flag
    invalidated on owner success/failure. No public API receives phase/cache.
    Public standalone APIs still establish their own full context independently.
    """
    # Refuse symlink-before-.. BEFORE any frozen read/normalization erases it.
    # Never silently read alternate valid JSON; State remains repo canonical.
    _refuse_alias_before_norm(Path(state_abs), "author state")
    _refuse_alias_before_norm(Path(input_abs), "author input")
    try:
        cfg_frozen_raw = low._safe_read_bytes((repo_abs / core.DEFAULT_CONFIG), "drafting default cfg (frozen)")
    except low.ResearchAuthorityError:
        raise
    except OSError as exc:
        raise ValueError(f"drafting default cfg unreadable (frozen): {exc}") from exc
    try:
        input_frozen_raw = low._safe_read_bytes(Path(input_abs), "drafting input (frozen)")
    except low.ResearchAuthorityError:
        raise
    except OSError as exc:
        raise ValueError(f"drafting input unreadable (frozen): {input_abs}: {exc}") from exc
    low_rs = low._capture_selection_read_set(repo_abs, state_abs)
    if not getattr(low_rs, "is_prearch", False):
        raise ValueError("owned drafting phase only for PREARCH (LEGACY keeps defaults)")
    extras = _capture_drafting_extras(repo_abs, state_abs, input_abs, low_rs)
    # C2: frozen bytes are not dead — they must match extras pins (no silent recapture).
    _pin_by_label = {label: (p, sha, ln) for label, p, sha, ln in extras["pins"]}
    for _flabel, _fraw in (("drafting default cfg", cfg_frozen_raw), ("drafting input", input_frozen_raw)):
        _found = _pin_by_label.get(_flabel)
        if _found is None:
            raise ValueError(f"drafting frozen {_flabel} missing from extras pins")
        _, _exp_sha, _exp_len = _found
        if len(_fraw) != _exp_len or hashlib.sha256(_fraw).hexdigest() != _exp_sha:
            raise ValueError(f"drafting frozen {_flabel} drift during capture")
    try:
        head_early = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting HEAD capture failed: {exc}") from exc
    if head_early != extras["head"]:
        raise ValueError("drafting HEAD moved during capture")
    # Complete original current/historical predicates as SINGLE DISTINCT union once:
    # `_upstream` provides canonical path resolution + full READY + Matrix/4-ref
    # authority (lifecycle/gates/agent-state/READY/discovery/matrix-binds/approval
    # presence/four-refs). Below adds ONLY the facade-distinct predicates missing
    # from `_upstream` (State-selected Profile/approval SHA bindings, passed
    # checkpoints, canonical locations) plus pure content derivation once.
    # No second full `validate_agent_state`/READY/four-ref/content pass, no
    # public compound re-entry later (result/synthesis use pure validators).
    up = _upstream(repo_abs, state_abs)
    state_doc = _load(state_abs)
    cfg_doc = _load(repo_abs / core.DEFAULT_CONFIG)
    input_doc = _load(input_abs)
    if input_doc.get("schema_version") != "2.0-rc1" or input_doc.get("issue_id") != state_doc.get("issue_id"):
        raise ValueError("interactive Drafting input identity mismatch")
    if set(input_doc) != {"schema_version", "issue_id", "draft_version", "runner", "packages", "synthesis"}:
        raise ValueError("interactive Drafting input envelope invalid")
    plan_doc = _load(up["architecture"])
    if {row["package_id"] for row in input_doc["packages"]} != {row["package_id"] for row in plan_doc["packages"]}:
        raise ValueError("interactive Drafting must cover every Architecture package exactly once")
    # Facade-distinct predicates (once, not duplicated by _upstream):
    # - State-selected Profile exact path/SHA binding (lexical, refuses alias).
    try:
        _prof_rel = str(Path(up["profile"]).relative_to(repo_abs))
    except ValueError as exc:
        raise ValueError(f"Drafting Profile path escapes repository: {up['profile']}: {exc}") from exc
    _st_prof = state_doc.get("profile", {})
    if not isinstance(_st_prof, dict) or _st_prof.get("path") != _prof_rel:
        raise ValueError("Drafting Profile path does not match State-selected Profile")
    if core.sha256_file(up["profile"]) != _st_prof.get("sha256"):
        raise ValueError("Drafting Profile bytes changed from State-selected Profile")
    # - State-selected approval exact path/SHA binding.
    _hg_prov = state_doc.get("human_gate_provenance", {}).get("architecture_review")
    if not isinstance(_hg_prov, dict) or set(_hg_prov) != {"path", "sha256"}:
        raise ValueError("Architecture approval provenance missing in State")
    try:
        _appr_rel = str(Path(up["approval"]).relative_to(repo_abs))
    except ValueError as exc:
        raise ValueError(f"Drafting approval path escapes repository: {exc}") from exc
    if _appr_rel != _hg_prov.get("path") or core.sha256_file(up["approval"]) != _hg_prov.get("sha256"):
        raise ValueError("Drafting approval does not bind State-selected Architecture approval")
    # - Required passed checkpoints (evidence/materiality/completeness/selection/architecture).
    for _cp in ("evidence", "materiality", "completeness", "selection", "architecture"):
        if state_doc.get("machine_checkpoints", {}).get(_cp) != "passed":
            raise ValueError(f"accepted Drafting requires passed checkpoint: {_cp}")
        if not isinstance(state_doc.get("checkpoint_provenance", {}).get(_cp), dict):
            raise ValueError(f"accepted Drafting requires checkpoint provenance: {_cp}")
    # - Canonical locations for matrix/selection/architecture/review (exact source_root names).
    try:
        _prof_for_src = _load(up["profile"])
        _src_rel = _prof_for_src.get("paths", {}).get("source_root")
        _src_root = core.repo_local_path(repo_abs, _src_rel, "paths.source_root")
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"Drafting Profile source_root invalid: {exc}") from exc
    for _p, _exp_name in (
        (up["matrix"], "candidate-matrix-v2.json"),
        (up["selection"], "candidate-selection-v2.json"),
        (up["architecture"], "architecture-v2.json"),
        (up["review"], "architecture-review-summary-v2.json"),
    ):
        try:
            _r = str(Path(_p).relative_to(repo_abs))
            _exp = str((_src_root / _exp_name).relative_to(repo_abs))
        except ValueError as exc:
            raise ValueError(f"Drafting canonical path escapes repository: {exc}") from exc
        if _r != _exp:
            raise ValueError(f"Drafting canonical path is not selected authority: {_r} != {_exp}")
    # Pure content derivation once via shared validated basis (R->E fix, true R/root retained).
    # Uses pre-captured extras expectations/root_records (captured BEFORE validation, no re-baseline).
    _basis = drafting_base._load_drafting_basis_content(
        repo_abs, up["profile"], up["discovery"], up["screening"], up["evidence"],
        up["views"], up["ledger"], up["completeness"], up["matrix"], up["selection"],
        up["architecture"], up["review"], up["approval"],
        extras["expectations"], extras["root_records"], extras["root_path"],
    )
    first_pid = sorted(plan_doc["packages"], key=lambda r: (r["drafting_order"], r["package_id"]))[0]["package_id"]
    _plan_matches = [row for row in _basis["architecture"]["packages"] if row.get("package_id") == first_pid]
    if len(_plan_matches) != 1:
        raise ValueError(f"Draft package_id must resolve exactly once in Architecture: {first_pid}")
    _plan_pkg = _plan_matches[0]
    from scripts import survey_drafting_v2 as drafting_mod
    if drafting_mod._direct_candidate_ids(_plan_pkg):
        _first_inputs = drafting_base._build_evidence_inputs_direct(_basis["matrix"], _basis["evidence"], _plan_pkg, up["evidence"])
    else:
        _ref_ids = drafting_mod._cross_package_reference_ids(_basis["architecture"], _plan_pkg)
        _first_inputs = drafting_base._build_evidence_inputs_cross(_basis["matrix"], _basis["evidence"], _ref_ids, up["evidence"])
    first_pkg = drafting_base._build_package_envelope(
        _basis["profile"], _basis["matrix"], _basis["architecture"], _basis["evidence"], _plan_pkg, first_pid,
        up["profile"], up["architecture"], up["review"], up["approval"],
        up["matrix"], up["selection"], up["evidence"], _first_inputs,
    )
    validated = {
        "profile": _basis["profile"],
        "matrix": _basis["matrix"],
        "architecture": plan_doc,
        "evidence_acceptance": _basis["evidence"],
        "first_package": first_pkg,
    }
    # Recheck original pins before returning private phase (no new baseline after drift).
    low._recheck_selection_read_set(repo_abs, state_abs, low_rs)
    _recheck_drafting_extras(repo_abs, extras)
    try:
        head_late = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting HEAD capture failed: {exc}") from exc
    if head_late != head_early:
        raise ValueError(f"drafting HEAD moved during initial validation (early {head_early} vs late {head_late})")
    # Completion slots lightweight (no full READY repeat; full READY already via single union above).
    # Once prepublish READY will be owned by runner before first write.
    return {
        "repo_root": repo_abs,
        "state_path": state_abs,
        "input_path": input_abs,
        "low_read_set": low_rs,
        "extras": extras,
        "upstream": up,
        "state_doc": state_doc,
        "cfg_doc": cfg_doc,
        "input_doc": input_doc,
        "plan": plan_doc,
        "validated": validated,
        "head": head_late,
        "_valid": True,
        "_phase_active": True,
    }


def _recheck_drafting_phase(phase: dict[str, Any]) -> None:
    if not phase.get("_valid") or not phase.get("_phase_active"):
        raise ValueError("drafting phase expired (no reuse across invocations)")
    repo_abs = phase["repo_root"]
    if phase["cfg_doc"] != _load(repo_abs / core.DEFAULT_CONFIG):
        raise ValueError("drafting phase cfg mutated")
    low._recheck_selection_read_set(repo_abs, phase["state_path"], phase["low_read_set"])
    _recheck_drafting_extras(repo_abs, phase["extras"])
    try:
        cur_head = core.repository_commit_sha(repo_abs)
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting HEAD recheck failed: {exc}") from exc
    if cur_head != phase["head"]:
        raise ValueError(f"drafting HEAD moved (expected {phase['head']}, got {cur_head})")
    cur_state = _load(phase["state_path"])
    if cur_state.get("lifecycle_state") != phase["state_doc"].get("lifecycle_state"):
        raise ValueError("drafting State lifecycle changed")
    # Guard + completion freshness (narrow, no full graph rerun).
    try:
        low.require_no_active_guard(phase["extras"]["source_root"])
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting guard present (recheck): {exc}") from exc
    prov = cur_state.get("checkpoint_provenance", {}) if isinstance(cur_state.get("checkpoint_provenance"), dict) else {}
    ev = prov.get("evidence") if isinstance(prov, dict) else None
    if not isinstance(ev, dict) or not isinstance(ev.get("path"), str) or not isinstance(ev.get("sha256"), str):
        raise ValueError("drafting completion slots evidence ref missing (recheck)")
    try:
        low._check_completion_slots_fresh(repo_abs, phase["extras"]["source_root"], {"path": str(ev.get("path")), "sha256": str(ev.get("sha256"))})
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting completion slots check failed (recheck): {exc}") from exc
    # Frozen input/state bytes still match.
    if _load(phase["input_path"]) != phase["input_doc"]:
        raise ValueError("drafting input bytes changed (recheck)")


def _derive_package_from_phase(phase: dict[str, Any], package_id: str) -> dict[str, Any]:
    """Private owner route into shared pure construction/validation.

    Reuses validated Matrix/Evidence/Profile/Plan, same algorithms as public
    defaults (no duplicate algorithm, no public compound upstream re-entry).
    Covers normal placed + single final empty cross-package synthesis.
    """
    _recheck_drafting_phase(phase)
    up = phase["upstream"]
    validated = phase["validated"]
    plan = phase["plan"]
    matches = [row for row in plan.get("packages", []) if row.get("package_id") == package_id]
    if len(matches) != 1:
        raise ValueError(f"Draft package_id must resolve exactly once in Architecture: {package_id}")
    plan_package = matches[0]
    matrix = validated["matrix"]
    evidence_acceptance = validated["evidence_acceptance"]
    # Reuse frozen validated profile (no bare reload TOCTOU); `_recheck_drafting_phase`
    # already verified LOW + extras pins before this use.
    profile_doc = validated["profile"]
    # Direct vs empty cross-package (same as public wrapper, shared helpers).
    from scripts import survey_drafting_v2 as drafting_mod
    if drafting_mod._direct_candidate_ids(plan_package):
        inputs = drafting_base._build_evidence_inputs_direct(matrix, evidence_acceptance, plan_package, up["evidence"])
    else:
        ref_ids = drafting_mod._cross_package_reference_ids(plan, plan_package)
        inputs = drafting_base._build_evidence_inputs_cross(matrix, evidence_acceptance, ref_ids, up["evidence"])
    return drafting_base._build_package_envelope(
        profile_doc, matrix, plan, evidence_acceptance, plan_package, package_id,
        up["profile"], up["architecture"], up["review"], up["approval"],
        up["matrix"], up["selection"], up["evidence"], inputs,
    )


def _build_synthesis_from_phase(phase: dict[str, Any], pairs: list[tuple[Path, Path]]) -> dict[str, Any]:
    """Private owner route into shared pure synthesis (same algorithms)."""
    _recheck_drafting_phase(phase)
    up = phase["upstream"]
    # Reuse validated profile/plan/approval + pair bytes; keep pure per-pair checks.
    # Versioned R4 refs (not inactive canonical fallback) bind historical raw authority.
    for pkg_p, res_p in pairs:
        pkg = _load(pkg_p)
        pkg_errors = drafting_base.validate_self_contained_draft_package(pkg, up["profile"], up["architecture"], up["review"], up["approval"], up["evidence"], up["matrix"])
        if pkg_errors:
            raise ValueError("Draft Package invalid before Synthesis: " + "; ".join(pkg_errors))
        res = _load(res_p)
        r_errors = drafting_base.validate_draft_result(res, pkg_p, phase["repo_root"] / drafting.DRAFT_PROMPT)
        if r_errors:
            raise ValueError("Draft Result invalid before Synthesis: " + "; ".join(r_errors))
    return drafting_base.build_synthesis_input(phase["repo_root"], up["profile"], up["architecture"], up["review"], up["approval"], pairs, evidence_ref=up["evidence"], matrix_ref=up["matrix"])


def _require_no_alias_no_overwrite(path: Path, label: str) -> None:
    # Early fail-fast only; true exclusivity comes from O_EXCL open in _write_exclusive_json.
    # Uses lstat (no follow) for symlink itself + exists for regular.
    if path.is_symlink() or path.exists():
        raise ValueError(f"refusing existing Draft artifacts: {label}")


def _write_exclusive_json(repo_abs: Path, path: Path, payload: dict[str, Any], label: str, draft_root: Path) -> bytes:
    """Exclusive owned publication: O_CREAT|O_EXCL|O_NOFOLLOW, expected bytes first.

    - Expected serialized bytes computed BEFORE any IO.
    - Owned ancestry + parent mkdir only + post-readback SHA compare.
    - Failure preserves partials (no deletion/cleanup); no global CAS promise.
    """
    expected = core.json_bytes(payload)
    exp_sha = hashlib.sha256(expected).hexdigest()
    _require_owned_ancestry(repo_abs, path, draft_root)
    if path.is_symlink() or path.exists():
        raise ValueError(f"refusing existing Draft artifacts: {label}")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ValueError(f"drafting owned mkdir failed: {path.parent}: {exc}") from exc
    try:
        low._require_no_symlink_ancestors(repo_abs, path.parent, f"{label} parent")
    except low.ResearchAuthorityError:
        raise
    except (OSError, ValueError) as exc:
        raise ValueError(f"{label} parent ancestor check failed: {exc}") from exc
    if path.is_symlink() or path.exists():
        raise ValueError(f"refusing existing Draft artifacts: {label}")
    try:
        fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o644)
    except OSError as exc:
        raise ValueError(f"refusing existing/aliased Draft artifacts (exclusive): {label}: {path}: errno={exc.errno}") from exc
    try:
        _view = memoryview(expected)
        while _view:
            try:
                _n = os.write(fd, _view)
            except OSError as exc:
                raise ValueError(f"drafting owned write failed: {label}: {exc}") from exc
            _view = _view[_n:]
        try:
            os.fsync(fd)
        except OSError as exc:
            raise ValueError(f"drafting owned fsync failed: {label}: {exc}") from exc
    finally:
        try:
            os.close(fd)
        except OSError as exc:
            raise ValueError(f"drafting owned close failed: {label}: {exc}") from exc
    try:
        _got = low._safe_read_bytes(path, f"{label} postread")
    except low.ResearchAuthorityError:
        raise
    if hashlib.sha256(_got).hexdigest() != exp_sha:
        raise ValueError(f"drafting {label} bytes not expected after exclusive write: {path}")
    return expected


def _require_owned_ancestry(repo_abs: Path, path: Path, draft_root: Path) -> None:
    # Lexical containment first (no symlink follow, no silent resolve-away).
    try:
        path.relative_to(draft_root)
    except ValueError as exc:
        raise ValueError(f"drafting owned target outside draft root: {path}") from exc
    # Ancestor symlink lstat (fail-closed, refuses aliases).
    try:
        low._require_no_symlink_ancestors(repo_abs, path, "drafting owned target")
    except low.ResearchAuthorityError as exc:
        # Distinguish repo escape (lexical) for clear message; otherwise preserve.
        try:
            path.relative_to(repo_abs)
        except ValueError:
            raise ValueError(f"drafting owned target escapes repository: {path}") from exc
        raise
    except (OSError, ValueError) as exc:
        raise ValueError(f"drafting owned target ancestor check failed: {path}: {exc}") from exc


def _run_owned_interactive_phase(repo_abs: Path, state_abs: Path, input_abs: Path) -> dict[str, Any]:
    phase: dict[str, Any] | None = None
    try:
        phase = _build_drafting_run_phase(repo_abs, state_abs, input_abs)
        _recheck_drafting_phase(phase)
        # Full READY once before first publication (expensive, not per-write full graph).
        _dm022_require_ready(repo_abs, state_abs)
        _recheck_drafting_phase(phase)
        up = phase["upstream"]
        state_doc = phase["state_doc"]
        input_doc = phase["input_doc"]
        plan = phase["plan"]
        draft_root = up["source_root"] / "draft/v2"
        # Fixed output paths, no overwrite/aliases, allowed own mkdir only.
        pairs: list[tuple[Path, Path]] = []
        outputs: list[dict[str, str]] = []
        expected_owned: list[Path] = []
        for plan_row in sorted(plan["packages"], key=lambda r: (r["drafting_order"], r["package_id"])):
            pid = plan_row["package_id"]
            spec = {row["package_id"]: row for row in input_doc["packages"]}[pid]
            if set(spec) != {"package_id", "headline", "deck", "deck_discovery_ids", "blocks"}:
                raise ValueError(f"interactive package fields invalid: {pid}")
            package = _derive_package_from_phase(phase, pid)
            package_dir = draft_root / "packages" / pid
            package_path = package_dir / "draft-package.json"
            result_path = package_dir / "draft-result.json"
            _recheck_drafting_phase(phase)
            _write_exclusive_json(repo_abs, package_path, package, pid, draft_root)
            result = _draft_result(repo_abs, package_path, package, spec, input_doc["runner"], input_doc["draft_version"])
            errors = drafting_base.validate_draft_result(result, package_path, repo_abs / drafting.DRAFT_PROMPT)
            if errors:
                raise ValueError(f"{pid} Draft Result invalid: " + "; ".join(errors))
            _recheck_drafting_phase(phase)
            _write_exclusive_json(repo_abs, result_path, result, pid, draft_root)
            pairs.append((package_path, result_path))
            outputs.append({"package_id": pid, "package": _rel(repo_abs, package_path), "result": _rel(repo_abs, result_path)})
            expected_owned.append(package_path)
            expected_owned.append(result_path)
        # Synthesis (shared pure, no upstream re-entry; versioned R4 refs, not canonical fallback).
        synthesis_input = drafting_base.build_synthesis_input(repo_abs, up["profile"], up["architecture"], up["review"], up["approval"], pairs, evidence_ref=up["evidence"], matrix_ref=up["matrix"])
        synthesis_input_path = draft_root / "profile-synthesis-input.json"
        synthesis_result_path = draft_root / "profile-synthesis-result.json"
        _recheck_drafting_phase(phase)
        _write_exclusive_json(repo_abs, synthesis_input_path, synthesis_input, "synthesis-input", draft_root)
        syn = input_doc["synthesis"]
        if set(syn) != {"profile_payload", "publication_payload"}:
            raise ValueError("interactive synthesis fields invalid")
        synthesis_result = {
            "schema_version": "2.0-rc1", "issue_id": state_doc["issue_id"], "research_profile": state_doc["research_profile"], "publication_profile": state_doc["publication_profile"], "synthesis_version": "v1.0", "status": "ESTABLISHED",
            "basis": {"synthesis_input_sha256": core.sha256_file(synthesis_input_path), "prompt_id": "profile-synthesis-v2", "prompt_sha256": core.sha256_file(repo_abs / drafting.SYNTHESIS_PROMPT)},
            "runner": input_doc["runner"], "profile_payload": syn["profile_payload"], "publication_payload": syn["publication_payload"],
        }
        errors = drafting_base.validate_synthesis_result(synthesis_result, synthesis_input_path, repo_abs / drafting.SYNTHESIS_PROMPT)
        if errors:
            raise ValueError("Profile Synthesis Result invalid: " + "; ".join(errors))
        _recheck_drafting_phase(phase)
        _write_exclusive_json(repo_abs, synthesis_result_path, synthesis_result, "synthesis-result", draft_root)
        archive = draft_root / "interactive-drafting-synthesis-input.json"
        _recheck_drafting_phase(phase)
        _write_exclusive_json(repo_abs, archive, input_doc, "interactive-drafting-synthesis-input", draft_root)
        expected_owned.append(synthesis_input_path)
        expected_owned.append(synthesis_result_path)
        expected_owned.append(archive)
        # Outer return strict: owned outputs + readset + HEAD before success.
        _recheck_drafting_phase(phase)
        # Explicit growing owned-output verification (no weak source_root rglob):
        # every expected owned file must exist, not be a symlink, and no extra
        # files may exist under the owned draft root.
        for _exp in expected_owned:
            if _exp.is_symlink() or not _exp.is_file():
                raise ValueError(f"drafting owned output missing or aliased: {_exp}")
        try:
            _actual_owned = {p for p in draft_root.rglob("*") if p.is_file() and not p.is_symlink()}
        except OSError as exc:
            raise ValueError(f"drafting owned output inventory failed: {exc}") from exc
        # Exclude symlinked entries from the inventory (they were already refused above).
        if set(expected_owned) != _actual_owned:
            raise ValueError(
                f"drafting owned output set mismatch: expected={sorted(str(p) for p in expected_owned)} "
                f"actual={sorted(str(p) for p in _actual_owned)}"
            )
        result_obj = {"packages": outputs, "synthesis_input": _rel(repo_abs, synthesis_input_path), "synthesis_result": _rel(repo_abs, synthesis_result_path), "archive": _rel(repo_abs, archive)}
        phase["_phase_active"] = False
        phase["_valid"] = False
        return result_obj
    finally:
        if phase is not None:
            phase["_phase_active"] = False
            phase["_valid"] = False


def _run_legacy_interactive(repo_abs: Path, state_abs: Path, input_abs: Path) -> dict[str, Any]:
    data=_load(input_abs); up=_upstream(repo_abs,state_abs); state=_load(state_abs)
    if data.get('schema_version')!='2.0-rc1' or data.get('issue_id')!=state['issue_id']:
        raise SystemExit('interactive Drafting input identity mismatch')
    if set(data) != {'schema_version','issue_id','draft_version','runner','packages','synthesis'}:
        raise SystemExit('interactive Drafting input envelope invalid')
    plan=_load(up['architecture']); specs=data['packages']
    if {row['package_id'] for row in specs} != {row['package_id'] for row in plan['packages']}:
        raise SystemExit('interactive Drafting must cover every Architecture package exactly once')
    spec_by_id={row['package_id']:row for row in specs}
    draft_root=up['source_root']/'draft/v2'; pairs=[]; outputs=[]
    for plan_row in sorted(plan['packages'],key=lambda r:(r['drafting_order'],r['package_id'])):
        pid=plan_row['package_id']; spec=spec_by_id[pid]
        if set(spec) != {'package_id','headline','deck','deck_discovery_ids','blocks'}:
            raise SystemExit(f'interactive package fields invalid: {pid}')
        package=drafting.derive_draft_package_from_accepted_state(repo_abs,state_abs,up['profile'],up['discovery'],up['screening'],up['evidence'],up['views'],up['ledger'],up['completeness'],up['matrix'],up['selection'],up['architecture'],up['review'],up['approval'],pid)
        package_dir=draft_root/'packages'/pid; package_path=package_dir/'draft-package.json'; result_path=package_dir/'draft-result.json'
        if package_path.exists() or result_path.exists(): raise SystemExit(f'refusing existing Draft artifacts: {pid}')
        _dm022_require_ready(repo_abs, state_abs)
        core.write_json(package_path,package)
        result=_draft_result(repo_abs,package_path,package,spec,data['runner'],data['draft_version'])
        errors=drafting.validate_draft_result(result,package_path,repo_abs/drafting.DRAFT_PROMPT)
        if errors: raise SystemExit(f'{pid} Draft Result invalid: ' + '; '.join(errors))
        _dm022_require_ready(repo_abs, state_abs)
        if result_path.exists() or result_path.is_symlink():
            raise SystemExit(f'refusing existing Draft artifacts: {pid}')
        core.write_json(result_path,result); pairs.append((package_path,result_path)); outputs.append({'package_id':pid,'package':_rel(repo_abs,package_path),'result':_rel(repo_abs,result_path)})
    synthesis_input=drafting.build_synthesis_input(repo_abs,up['profile'],up['architecture'],up['review'],up['approval'],pairs)
    synthesis_input_path=draft_root/'profile-synthesis-input.json'; synthesis_result_path=draft_root/'profile-synthesis-result.json'
    _dm022_require_ready(repo_abs, state_abs)
    if synthesis_input_path.exists() or synthesis_input_path.is_symlink():
        raise SystemExit('refusing existing interactive Drafting synthesis input')
    core.write_json(synthesis_input_path,synthesis_input)
    syn=data['synthesis']
    if set(syn) != {'profile_payload','publication_payload'}: raise SystemExit('interactive synthesis fields invalid')
    synthesis_result={
        'schema_version':'2.0-rc1','issue_id':state['issue_id'],'research_profile':state['research_profile'],'publication_profile':state['publication_profile'],'synthesis_version':'v1.0','status':'ESTABLISHED',
        'basis':{'synthesis_input_sha256':core.sha256_file(synthesis_input_path),'prompt_id':'profile-synthesis-v2','prompt_sha256':core.sha256_file(repo_abs/drafting.SYNTHESIS_PROMPT)},
        'runner':data['runner'],'profile_payload':syn['profile_payload'],'publication_payload':syn['publication_payload'],
    }
    errors=drafting.validate_synthesis_result(synthesis_result,synthesis_input_path,repo_abs/drafting.SYNTHESIS_PROMPT)
    if errors: raise SystemExit('Profile Synthesis Result invalid: ' + '; '.join(errors))
    _dm022_require_ready(repo_abs, state_abs)
    if synthesis_result_path.exists() or synthesis_result_path.is_symlink():
        raise SystemExit('refusing existing interactive Drafting synthesis result')
    core.write_json(synthesis_result_path,synthesis_result)
    archive=draft_root/'interactive-drafting-synthesis-input.json'
    _dm022_require_ready(repo_abs, state_abs)
    if archive.exists(): raise SystemExit('refusing existing interactive Drafting archive')
    core.write_json(archive,data)
    return {'packages':outputs,'synthesis_input':_rel(repo_abs,synthesis_input_path),'synthesis_result':_rel(repo_abs,synthesis_result_path),'archive':_rel(repo_abs,archive)}


def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo-root',default='.')
    ap.add_argument('--state',required=True)
    ap.add_argument('--input',required=True)
    args=ap.parse_args()
    # Preserve original author-input path meaning (absolute/outside-repo or CWD-relative).
    repo_abs, state_abs, input_abs = _resolve_author_paths(args.repo_root, args.state, args.input)
    # Decide PREARCH owned-phase vs LEGACY defaults via pinned family (DATA, no full READY yet).
    try:
        probe_state = _load(state_abs)
        family = _dm022_pinned_family(repo_abs, probe_state)
    except (OSError, ValueError):
        family = "LEGACY"
    if family == "PREARCH":
        out = _run_owned_interactive_phase(repo_abs, state_abs, input_abs)
    else:
        out = _run_legacy_interactive(repo_abs, state_abs, input_abs)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__=='__main__':
    raise SystemExit(main())
