#!/usr/bin/env python3
"""Validate the port against its source and pre-port map IDs; requires Pillow.

python3 tools/sevii/validate.py ../pokecrossroads-reference
"""
import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image
from convert_tilesets import ROOT, GROUPS, NAMES, read_words, tiles_from_png

BASE = '6020f3aec909024597080387c226b4f547652a14'


def read_json(path):
    return json.loads(path.read_text())


def base_json(path):
    return json.loads(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT))


def validate(source):
    source = Path(source)
    groups = read_json(ROOT/'data/maps/map_groups.json')
    old_groups = base_json('data/maps/map_groups.json')
    assert groups['group_order'][:len(old_groups['group_order'])] == old_groups['group_order']
    for name in old_groups['group_order']:
        assert groups[name] == old_groups[name], name
    layouts = read_json(ROOT/'data/layouts/layouts.json')['layouts']
    old_layouts = base_json('data/layouts/layouts.json')['layouts']
    assert layouts[:len(old_layouts)] == old_layouts
    layouts = {l['id']:l for l in layouts}
    src_layouts = {l['id']:l for l in read_json(source/'data/layouts/layouts.json')['layouts']}
    maps = {m['id']:m for p in (ROOT/'data/maps').glob('Sevii*/map.json') for m in [read_json(p)]}
    assert len(maps) == 6
    manifest = read_json(ROOT/'tools/sevii/conversion.json')
    for group, names in GROUPS.items():
        conversion = manifest['groups'][group]
        mapping = {int(k):v for k,v in conversion['metatiles'].items()}
        tiles = {int(k):v for k,v in conversion['tiles'].items()}
        primary, secondary = [source/p for p in conversion['tilesets']]
        original_metas = [read_words(p/'metatiles.bin') for p in (primary, secondary)]
        original_tiles = tiles_from_png(primary/'tiles.png')[:640] + tiles_from_png(secondary/'tiles.png')
        if group in ('Village', 'Harbor'):
            for start, folder in [(416, 'water_current_landwatersedge'), (464, 'sandwatersedge'), (508, 'flower')]:
                frame = tiles_from_png(primary/'anim'/folder/'0.png')
                original_tiles[start:start+len(frame)] = frame
        dest = ROOT/'data/tilesets/primary'/f'sevii_{group.lower()}'
        converted_tiles = tiles_from_png(dest/'tiles.png')
        for old, new in tiles.items():
            assert converted_tiles[new].tobytes() == original_tiles[old].tobytes(), (group, old)
        metas = read_words(dest/'metatiles.bin')
        for old, new in mapping.items():
            bank, index = (0, old) if old < 640 else (1, old-640)
            for i, original in enumerate(original_metas[bank][index*8:index*8+8]):
                converted = metas[new*8+i]
                assert converted == (original & ~1023) | tiles[original & 1023]
                assert converted >> 12 < 13, (group, 'palette outside map banks')
        for i in range(13):
            original = (primary if i < 7 else secondary)/'palettes'/f'{i:02}.pal'
            assert (dest/'palettes'/f'{i:02}.pal').read_bytes() == original.read_bytes()
        for name in names:
            sm = read_json(source/'data/maps'/name/'map.json')
            sl = src_layouts[sm['layout']]
            m = read_json(ROOT/'data/maps'/NAMES[name]/'map.json')
            l = layouts[m['layout']]
            assert (l['width'], l['height']) == (sl['width'], sl['height'])
            for key in ('blockdata_filepath', 'border_filepath'):
                old_blocks = read_words(source/sl[key])
                new_blocks = read_words(ROOT/l[key])
                expected = [(w & ~1023) | mapping[w & 1023] for w in old_blocks]
                if key == 'blockdata_filepath' and 'PokemonCenter_2F' in name:
                    for x, y in [(5, 1), (9, 1)]:
                        expected[y*l['width']+x] |= 0xC00
                assert new_blocks == expected, name
            for index, warp in enumerate(m['warp_events']):
                target = maps[warp['dest_map']]
                inverse = target['warp_events'][int(warp['dest_warp_id'])]
                assert inverse['dest_map'] == m['id']
                assert int(inverse['dest_warp_id']) == index
    # Preserve the old ferry and every existing event at Lilycove Harbor.
    harbor = read_json(ROOT/'data/maps/LilycoveCity_Harbor/map.json')
    old_harbor = base_json('data/maps/LilycoveCity_Harbor/map.json')
    assert harbor['object_events'][:-1] == old_harbor['object_events']
    harbor['object_events'] = old_harbor['object_events']
    assert harbor == old_harbor
    scripts = '\n'.join(p.read_text() for p in (ROOT/'data/maps').glob('Sevii*/scripts.inc'))
    assert 'InitRoamer' not in scripts
    assert not any(line.strip().startswith(('setflag ', 'clearflag ', 'setvar ', 'addvar ')) for line in scripts.splitlines())
    print('PASS: six reciprocal maps; original map/layout IDs and ferry preserved;')
    print('source graphics, palettes, collision and elevation preserved (two documented blocked link exits);')
    print('no progression flag/variable writes or roaming-Pokemon initialization in new scripts.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    validate(parser.parse_args().source)
