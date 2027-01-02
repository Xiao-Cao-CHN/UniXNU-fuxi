#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Stage Xiaomi 13 (fuxi) CS35L41 speaker Protection firmware and tuning and the stock speaker graph for the Data addon."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

DEVICE = Path(os.environ.get('UNIXNU_DEVICE') or Path(__file__).resolve().parents[1]).resolve()


# Written by drivers/QcomCs35l41Audio/tools/build_speaker_graph.py; AudioFirmware.c reads it by this name.
GRAPH_NAME = 'speaker.graph'


def pinned_files() -> dict[str, tuple[int, str]]:
    """Pinned digests by path below .cache/firmware/fuxi."""
    spec = importlib.util.spec_from_file_location('_fuxi_extract_fw', DEVICE / 'scripts/extract-fuxi-firmware.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return {rel: pin for rel, pin in module.PINNED_FILES.items() if rel.startswith(('cs35l41/', 'audio/'))}


def verified(src: Path, size: int, sha256: str) -> Path:
    if not src.is_file():
        raise SystemExit(f'Missing fuxi audio file {src} '
                         '(run scripts/download-fuxi-firmware.py && scripts/extract-fuxi-firmware.py)')
    blob = src.read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if len(blob) != size or digest != sha256:
        raise SystemExit(f'{src.name} mismatch: got {len(blob)} B sha256={digest}, want {size} B sha256={sha256}')
    return src


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', type=Path, default=DEVICE / '.cache/firmware/fuxi',
                        help='Directory with the extracted cs35l41 and audio files')
    args = parser.parse_args()

    header = (DEVICE / 'package/AudioFirmware.h').read_text()
    m = re.search(r'#define FUXI_AUDIO_FIRMWARE_PREFIX "([^"]+)"', header)
    if not m:
        raise SystemExit('Missing FUXI_AUDIO_FIRMWARE_PREFIX in package/AudioFirmware.h')
    prefix = m.group(1)

    source = args.source.expanduser().resolve()
    out = args.output.resolve()
    dest_dir = out / prefix
    dest_dir.mkdir(parents=True, exist_ok=True)
    files = {}
    config = {}
    for rel, (size, sha256) in pinned_files().items():
        src = verified(source / rel, size, sha256)
        if rel.startswith('audio/'):
            config[src.name] = src
            continue
        shutil.copy2(src, dest_dir / src.name)
        (dest_dir / src.name).chmod(0o644)
        files[src.name] = {'bytes': size, 'sha256': sha256}

    graph = dest_dir / GRAPH_NAME
    subprocess.run([sys.executable, str(DEVICE / 'drivers/QcomCs35l41Audio/tools/build_speaker_graph.py'),
                    '--acdb', str(config['Tutu_acdb_cal.acdb']), '--effect', str(config['dax-default.xml']),
                    '--volumes', str(config['audio_policy_engine_stream_volumes.xml']), str(graph)], check=True)
    graph.chmod(0o644)
    files[GRAPH_NAME] = {'bytes': graph.stat().st_size, 'sha256': hashlib.sha256(graph.read_bytes()).hexdigest()}

    report = {'staged': True, 'firmware_prefix': prefix, 'directory': prefix, 'files': files}
    (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'Staged fuxi speaker files: {dest_dir} ({len(files)} files)')


if __name__ == '__main__':
    main()
