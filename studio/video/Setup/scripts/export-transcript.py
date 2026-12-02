#!/usr/bin/env python3
"""export-transcript.py — derive a cut-aligned caption transcript from the SAME
WhisperX large-v3 words used for the rough cut. NO re-transcription.

The rough cut transcribes the RAW footage (raw timeline). Captions need the
transcript aligned to the CUT output (a reordered subset of raw segments). Since
cuts.json records exactly which raw segments survived and in what order, we remap
the kept words to the output timeline arithmetically — same large-v3 quality,
correct timings, zero extra ML.

This is ALSO where transcription mistakes get fixed. Because this script writes
the canonical transcript (outputs/<job>.transcript.json) — the single source of
truth every downstream step reads (graphics-plan, captions, both formats) — the
spelling/brand corrections supplied explicitly or saved with the job are applied HERE,
once, so the fix propagates everywhere instead of being patched per caption build.
'auto' entries are replaced silently; 'flag' entries are printed for eyeballing.

Output shape is {language_code, words:[{text,start,end,type}]} in seconds —
the format HyperFrames caption tooling treats as already-normalized, so any
consumer skips its own whisper pass.

usage: export-transcript.py <words.json> <cuts.json> <out.json> [corrections.json]
"""
import sys as _platform_sys
from pathlib import Path as _PlatformPath
_platform_sys.path.insert(0, str(_PlatformPath(__file__).resolve().parent))
import platform_tools as _platform_tools
import json
import os
import pathlib
import re
import sys


# leading punctuation / core word / trailing punctuation
_SPLIT = re.compile(r"^(\W*)(.*?)(\W*)$")


def find_corrections(out_path, explicit):
    """Use only an explicitly selected shared dictionary.

    Per-job corrections are merged by load_corrections. Never search ancestor
    folders or a separate editor installation for an implicit dictionary.
    """
    candidates = []
    if explicit:
        candidates.append(pathlib.Path(explicit))
    env = os.environ.get("CAPTION_CORRECTIONS")
    if env:
        candidates.append(pathlib.Path(env))
    for c in candidates:
        if c and c.exists():
            return c
    return None


def load_corrections(out_path, explicit):
    """Returns (AUTO dict lowercased-key→replacement, FLAG set lowercased).
    Merges an optional per-job override at <job>/corrections.local.json so a single
    video can carry context-specific fixes (e.g. a word that is only a mishear in
    THIS clip's context) without loosening the shared, conservative map."""
    path = find_corrections(out_path, explicit)
    auto, flag = {}, set()
    if path:
        cfg = json.load(open(path))
        auto = {k.lower(): v for k, v in cfg.get("auto", {}).items()}
        flag = {w.lower() for w in cfg.get("flag", [])}
        print(f"[export-transcript] corrections ← {path}")
    else:
        print("[export-transcript] no caption-corrections.json found — skipping fixes")
    # per-job local override sits in the job folder: <repo>/projects/<job>/corrections.local.json
    parents = pathlib.Path(out_path).resolve().parents
    if len(parents) >= 2:
        local = parents[1] / "corrections.local.json"
        if local.exists():
            lc = json.load(open(local))
            auto.update({k.lower(): v for k, v in lc.get("auto", {}).items()})
            flag = (flag | {w.lower() for w in lc.get("flag", [])}) - set(auto)
            print(f"[export-transcript] + per-job overrides ← {local}")
    return auto, flag


def fix_word(text, auto, flag):
    """Returns (corrected_text, note). note is ('auto', orig, new) | ('flag', orig) | None.
    Preserves surrounding punctuation; matches whole core word, case-insensitive.
    Single-token keys only — multi-word keys are handled by fix_phrases()."""
    pre, core, post = _SPLIT.match(text).groups()
    low = core.lower()
    if low in auto:
        return pre + auto[low] + post, ("auto", core, auto[low])
    if low in flag:
        return text, ("flag", core)
    return text, None


def _cores(words):
    """Lowercased punctuation-stripped core + the punct parts, per word."""
    out = []
    for w in words:
        pre, core, post = _SPLIT.match(w["text"]).groups()
        out.append((pre, core, post))
    return out


def fix_phrases(words, auto, flag):
    """Apply MULTI-WORD dictionary keys ('claude code' → 'Claude Code') to the word
    list, preserving per-word timing alignment. Returns (new_words, fixes, flags).

    Matching: case-insensitive on punctuation-stripped cores, longest key first,
    non-overlapping, left-to-right. Interior punctuation BLOCKS a match — a token
    with trailing punct inside the span ('open, code') means the phrase is broken
    speech, not the term. Leading punct of the first token and trailing punct of
    the last are preserved.

    Replacement mapping keeps timestamps truthful for every consumer:
      - N source tokens → N replacement words: swapped per token; count and every
        timestamp unchanged.
      - fewer replacement words (e.g. 'open code' → 'OpenCode'): the FIRST token
        takes the whole replacement and its `end` extends to the span's last
        token; absorbed tokens are REMOVED. (A kept-but-blank word would be a
        phantom entry positional consumers like build_reel.py index straight
        into; captions/build.py filters empties, but not everyone does.)
      - more replacement words: the extras join the last token (count unchanged).
    """
    phrase_auto = {k: v for k, v in auto.items() if " " in k}
    phrase_flag = {k for k in flag if " " in k}
    if not phrase_auto and not phrase_flag:
        return words, [], []

    keys = sorted(
        [(k.split(), v, "auto") for k, v in phrase_auto.items()]
        + [(k.split(), None, "flag") for k in phrase_flag],
        key=lambda t: -len(t[0]),
    )
    parts = _cores(words)
    fixes, flags_hit = [], []
    out, i = [], 0
    while i < len(words):
        matched = False
        for key_toks, repl, kind in keys:
            n = len(key_toks)
            if i + n > len(words):
                continue
            span = list(range(i, i + n))
            if any(parts[j][1].lower() != key_toks[j - i] for j in span):
                continue
            # interior punctuation breaks the phrase: no trailing punct on tokens
            # before the last, no leading punct on tokens after the first
            if any(parts[j][2] for j in span[:-1]) or any(parts[j][0] for j in span[1:]):
                continue
            orig_phrase = " ".join(parts[j][1] for j in span)
            if kind == "flag":
                flags_hit.append(orig_phrase)
                continue  # report-only; keep looking for an auto match
            pre = parts[i][0]
            post = parts[i + n - 1][2]
            repl_words = repl.split()
            if len(repl_words) == n:
                for k2, j in enumerate(span):
                    w = dict(words[j])
                    w["text"] = (pre if j == i else "") + repl_words[k2] + (post if j == i + n - 1 else "")
                    out.append(w)
            elif len(repl_words) < n:
                w = dict(words[i])
                w["text"] = pre + repl + post
                w["end"] = words[i + n - 1]["end"]  # span's true end; neighbors untouched
                out.append(w)
            else:
                for k2 in range(n - 1):
                    w = dict(words[i + k2])
                    w["text"] = (pre if k2 == 0 else "") + repl_words[k2]
                    out.append(w)
                w = dict(words[i + n - 1])
                w["text"] = " ".join(repl_words[n - 1:]) + post
                out.append(w)
            fixes.append((orig_phrase, repl))
            i += n
            matched = True
            break
        if not matched:
            out.append(words[i])
            i += 1
    return out, fixes, flags_hit


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit("usage: export-transcript.py <words.json> <cuts.json> <out.json> [corrections.json]")
    words_path, cuts_path, out_path = sys.argv[1:4]
    corrections_arg = sys.argv[4] if len(sys.argv) == 5 else None

    with open(words_path) as f:
        wdata = json.load(f)
    with open(cuts_path) as f:
        cuts = json.load(f)

    auto, flag = load_corrections(out_path, corrections_arg)

    # index raw words by clip basename, preserving transcript order
    by_clip = {}
    for clip in wdata.get("clips", []):
        by_clip[os.path.basename(clip["clip"])] = clip.get("words", [])

    out_words = []
    cursor = 0.0  # running position on the OUTPUT timeline
    seen = set()  # raw-word identities already emitted — guards a word that straddles two
                  # abutting same-clip segments from being double-counted in the transcript
    for seg in cuts.get("segments", []):
        clip = os.path.basename(seg["clip"])
        s, e = float(seg["start"]), float(seg["end"])
        dur = e - s
        if dur <= 0:
            continue
        for w in by_clip.get(clip, []):
            ws, we = w.get("start"), w.get("end")
            if ws is None or we is None:
                continue
            # keep any word overlapping the kept segment; clamp to the segment
            if we <= s or ws >= e:
                continue
            if id(w) in seen:        # already emitted by an abutting segment — don't double-count
                continue
            seen.add(id(w))
            cs, ce = max(ws, s), min(we, e)
            out_words.append({
                "text": str(w.get("w", "")).strip(),
                "start": round(cursor + (cs - s), 3),
                "end": round(cursor + (ce - s), 3),
                "type": "word",
            })
        cursor += dur

    out_words = [w for w in out_words if w["text"]]

    # apply the dictionary to the canonical transcript — once, here, for everyone downstream
    fixes, flags = [], []
    for w in out_words:
        new, note = fix_word(w["text"], auto, flag)
        if note and note[0] == "auto":
            w["text"] = new
            fixes.append((note[1], note[2]))
        elif note and note[0] == "flag":
            flags.append(note[1])

    # multi-word keys ('claude code' → 'Claude Code') — phrase pass over the token stream
    n_before = len(out_words)
    out_words, phrase_fixes, phrase_flags = fix_phrases(out_words, auto, flag)
    fixes.extend(phrase_fixes)
    flags.extend(phrase_flags)
    if len(out_words) != n_before:
        print(f"[export-transcript] phrase merge: {n_before} → {len(out_words)} words "
              f"(a multi-word term collapsed into one token; timings stay truthful)")

    text = " ".join(w["text"] for w in out_words)
    text = re.sub(r"\s+([,.!?;:])", r"\1", text).strip()

    with open(out_path, "w") as f:
        json.dump({
            "text": text,
            "language_code": "en",
            "engine": "whisperx-large-v3 (remapped from raw cut, no re-transcription)",
            "words": out_words,
        }, f, indent=2)
    print(f"[export-transcript] {len(out_words)} words → {out_path}")
    if fixes:
        uniq = sorted(set(fixes))
        print("[export-transcript] auto-fixed:", ", ".join(f"{a}→{b}" for a, b in uniq))
    if flags:
        print("[export-transcript] ⚠ REVIEW these in context:", ", ".join(sorted(set(flags))))


if __name__ == "__main__":
    main()
