#!/usr/bin/env python3
"""Build a 720p rough cut and its word clock directly from the original footage."""
import argparse
from fractions import Fraction
import math
from pathlib import Path
import subprocess
import sys

import workflow as w

ROOT = Path(__file__).resolve().parent.parent


def cut_graph(job, cuts, gain):
    (width, height, fps), _, override = w.media.expected_media(job)
    if override:
        raise ValueError('Apply approved crop or delivery conversion after the source cut.')

    inputs, filters, labels, snapped = {}, [], [], []
    frames = 0
    for i, segment in enumerate(cuts['segments']):
        source = w.inside(job, Path('raw') / segment['clip'])
        if not source.is_relative_to(job / 'raw') or not source.is_file():
            raise ValueError('A cut must use an existing clip inside raw/.')
        if source not in inputs:
            sw, sh, rate, stream = w.media.probe(source)
            if (sw, sh, rate) != (width, height, fps):
                raise ValueError('Normalize mixed geometry deliberately before the rough cut.')
            if Fraction(stream.get('avg_frame_rate', '0/1')) != rate:
                raise ValueError('Resolve variable source cadence before the rough cut.')
            if stream.get('color_transfer') in {'smpte2084', 'arib-std-b67'}:
                raise ValueError('HDR input needs a declared color-managed SDR conversion.')
            inputs[source] = len(inputs), float(stream.get('duration', 0))
        index, duration = inputs[source]
        first = math.floor(float(segment['start']) * fps + 1e-7)
        last = math.ceil(float(segment['end']) * fps - 1e-7)
        start, end = float(first / fps), float(last / fps)
        if first < 0 or last <= first or (duration and end > duration + 1 / fps):
            raise ValueError('Invalid cut interval.')
        filters.extend([
            f'[{index}:v]trim=start_frame={first}:end_frame={last},setpts=N/({fps})/TB[v{i}]',
            f'[{index}:a]atrim=start={start:.12f}:end={end:.12f},'
            f'asetpts=PTS-STARTPTS,aresample=48000:ochl=stereo[a{i}]',
        ])
        labels.append(f'[v{i}][a{i}]')
        snapped.append({**segment, 'start': start, 'end': end})
        frames += last - first
    if not snapped:
        raise ValueError('No kept segments.')

    filters.extend([
        ''.join(labels) + f'concat=n={len(snapped)}:v=1:a=1[vc][ac]',
        f'[ac]volume={gain}dB,alimiter=limit=0.501:level=disabled:attack=5:release=50[ao]',
    ])
    contract = {'width': width, 'height': height, 'fps': fps}
    return inputs, filters, snapped, contract, frames


def encode(output, inputs, filters, contract, frames, preview):
    build = w.feature('video-build')
    video = '[vc]'
    expected = contract
    if preview:
        expected = build.preview_contract(contract)
        if (expected['width'], expected['height']) != (contract['width'], contract['height']):
            filters = [*filters, f"[vc]scale={expected['width']}:{expected['height']}[review]"]
            video = '[review]'

    command = ['ffmpeg', '-v', 'error', '-y', '-filter_complex_threads', '2']
    for source in inputs:
        command.extend(['-i', str(source)])
    command.extend([
        '-filter_complex', ';'.join(filters), '-map', video, '-map', '[ao]',
        '-r', str(contract['fps']), '-fps_mode', 'cfr', '-c:v', 'libx264', '-preset', 'fast',
        '-crf', '21' if preview else '14', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', str(output),
    ])
    print(f'Encoding {expected["width"]}×{expected["height"]} at {contract["fps"]} fps…', flush=True)
    subprocess.run(command, check=True)
    if preview:
        build.verify(output, {**expected, 'frames': frames, 'audio_streams': 1})
    else:
        width, height, fps, stream = w.media.probe(output)
        if (width, height, fps) != (contract['width'], contract['height'], contract['fps']) or (
            Fraction(stream['avg_frame_rate']) != fps or int(stream['nb_frames']) != frames
        ):
            raise ValueError('Native cut does not match the approved frame grid.')


def splice(job, gain):
    state = w.read(job / 'job.json')
    if state['approvals'].get('rough-cut'):
        raise ValueError('Invalidate the locked rough cut before rebuilding it.')
    cuts_path = job / 'transcript/cuts.json'
    words_path = job / 'transcript/words.json'
    inputs_sha = {path: w.sha(path) for path in (cuts_path, words_path)}
    cuts, words = w.read(cuts_path), w.read(words_path)
    if words.get('unaligned') and not words.get('unaligned_reviewed'):
        raise ValueError('Resolve and record the unaligned-word review before splicing.')
    inputs, filters, snapped, contract, frames = cut_graph(job, cuts, gain)

    output = job / 'outputs' / f'{job.name}.rough-preview.mp4'
    transcript = job / 'outputs' / f'{job.name}.transcript.json'
    temp = output.with_name('.rough-preview.building.mp4')
    temp_cuts = cuts_path.with_name('.cuts.building.json')
    temp_words = transcript.with_name('.transcript.building.json')
    preview_receipt = job / w.ROUGH_PREVIEW_RECEIPT
    try:
        encode(temp, inputs, filters, contract, frames, preview=True)
        cuts['segments'] = snapped
        w.write(temp_cuts, cuts)
        subprocess.run([
            sys.executable, str(ROOT / 'scripts/export-transcript.py'),
            str(words_path), str(temp_cuts), str(temp_words),
        ], check=True)
        timeline = w.read(temp_words)
        timeline['language_code'] = words.get('language', 'en')
        w.write(temp_words, timeline)
        if any(w.sha(path) != digest for path, digest in inputs_sha.items()):
            raise ValueError('The cut sheet or raw transcript changed during encoding. Retry from the current inputs.')

        receipt = {'cuts_sha256': w.sha(temp_cuts), 'sha256': w.sha(temp),
                   'frames': frames, 'gain_db': gain}
        # Remove the commit record before replacing any of its files.
        preview_receipt.unlink(missing_ok=True)
        temp.replace(output)
        temp_words.replace(transcript)
        temp_cuts.replace(cuts_path)
        w.write(preview_receipt, receipt)
        print('Rough cut:', output)
    finally:
        for staged in (temp, temp_cuts, temp_words):
            staged.unlink(missing_ok=True)


def ensure_native_cut(job, state, basis):
    receipt_path = job / 'transcript/.native-cut.json'
    output = job / 'outputs' / f'{job.name}.mp4'
    if receipt_path.is_file() and output.is_file():
        receipt = w.read(receipt_path)
        if receipt.get('rough_basis') == basis and receipt.get('sha256') == w.sha(output):
            return

    preview = w.read(job / w.ROUGH_PREVIEW_RECEIPT)
    cuts = w.read(job / 'transcript/cuts.json')
    inputs, filters, snapped, contract, frames = cut_graph(job, cuts, preview['gain_db'])
    if frames != preview['frames'] or snapped != cuts['segments']:
        raise ValueError('Native cut must use the frame intervals from the approved preview.')

    temp = output.with_name('.native-cut.building.mp4')
    try:
        print('Preparing the native cut from originals for creative work…', flush=True)
        encode(temp, inputs, filters, contract, frames, preview=False)
        if w.rough_basis(job) != basis:
            raise ValueError('The approved preview or timeline changed during native encoding.')
        w.source_check(job, state)
        receipt = {'rough_basis': basis, 'sha256': w.sha(temp)}
        temp.replace(output)
        w.write(receipt_path, receipt)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job')
    parser.add_argument('--gain-db', type=float, default=10)
    args = parser.parse_args()
    if not math.isfinite(args.gain_db):
        parser.error('Gain must be finite.')
    job = w.job_path(args.job)
    with w.rough_lock(job):
        splice(job, args.gain_db)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
