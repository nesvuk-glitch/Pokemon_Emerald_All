#!/usr/bin/env python3
"""Convert the selected Crossroads FRLG layouts to unmodified Emerald tilesets.

Usage: python3 tools/sevii/convert_tilesets.py /path/to/pokecrossroads
Requires Pillow. Source revision: e05c82865d38a6638173fd30b2c830d1250aa50d.
Only graphics/layouts are generated; the Hoenn-specific scripts are maintained
separately. Original metatile collision/elevation bits and palettes are preserved.
"""
import argparse
import json
import re
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
GROUPS = {
    'Village': ['OneIsland_Frlg'],
    'Harbor': ['OneIsland_Harbor_Frlg'],
    'House': ['OneIsland_House1_Frlg', 'OneIsland_House2_Frlg'],
    'Center': ['OneIsland_PokemonCenter_1F_Frlg', 'OneIsland_PokemonCenter_2F_Frlg'],
}
NAMES = {n: 'Sevii' + n.removesuffix('_Frlg') for ns in GROUPS.values() for n in ns}
BEHAVIOR_OVERRIDES = {
    'MB_SIGNPOST': 'MB_NORMAL',
    'MB_PAINTING': 'MB_NORMAL',
    'MB_ROCK_STAIRS': 'MB_NORMAL',
    # Emerald's escalator animation writes hardcoded Emerald metatiles.
    # Use ordinary fade transitions while keeping the original stair graphics.
    'MB_UP_ESCALATOR': 'MB_NON_ANIMATED_DOOR',
    'MB_DOWN_ESCALATOR': 'MB_NON_ANIMATED_DOOR',
    # These are descriptive furniture in this port, not FRLG multiplayer UI.
    'MB_CABINET': 'MB_NORMAL', 'MB_KITCHEN': 'MB_NORMAL',
    'MB_FOOD': 'MB_NORMAL', 'MB_BOOKSHELF': 'MB_NORMAL',
    'MB_CABLE_CLUB_WIRELESS_MONITOR': 'MB_NORMAL',
    'MB_BATTLE_RECORDS': 'MB_NORMAL',
    'MB_REGION_MAP': 'MB_NORMAL',
}

def read_words(path, kind='H'):
    data = path.read_bytes()
    return list(struct.unpack('<' + kind * (len(data) // struct.calcsize(kind)), data))

def write_words(path, words, kind='H'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack('<' + kind * len(words), *words))

def enum_values(path):
    text = re.sub(r'/\*.*?\*/|//[^\n]*', '', path.read_text(), flags=re.S)
    defines = re.findall(r'#define\s+(MB_\w+)\s+(0x[0-9A-Fa-f]+|[0-9]+)\b', text)
    if defines:
        return {k:int(v,0) for k,v in defines}
    result, value = {}, 0
    for token in re.search(r'enum\s*\{(.*?)\}', text, re.S)[1].split(','):
        token = token.strip()
        if not token:
            continue
        name, *assigned = token.split('=')
        if assigned:
            value = int(assigned[0].strip(), 0)
        result[name.strip()] = value
        value += 1
    return result

def tiles_from_png(path):
    im = Image.open(path)
    assert im.mode == 'P', path
    return [im.crop((x,y,x+8,y+8)) for y in range(0, im.height, 8)
            for x in range(0, im.width, 8)]

def write_tile_png(path, tiles):
    im = Image.new('P', (128, 256))
    im.putpalette([v for i in range(256) for v in (i, i, i)])
    for i, tile in enumerate(tiles):
        im.paste(tile, ((i % 16)*8, (i // 16)*8))
    im.save(path, bits=4)

def main(source):
    source = Path(source)
    # Emerald's door-frame stride is 32 pixels high. Pad above each FRLG
    # 16-pixel frame so the custom lower-block renderer can use that stride.
    for kind, original in [('house', 'sevii_123'), ('center', 'one_island_poke_center')]:
        frames = Image.open(source/f'graphics/door_anims/{original}.png')
        padded = Image.new('P', (16, 96))
        padded.putpalette(frames.getpalette())
        for i in range(3):
            padded.paste(frames.crop((0, i*16, 16, (i+1)*16)), (0, i*32+16))
        padded.save(ROOT/f'graphics/door_anims/sevii_{kind}.png', bits=4)
    for folder, suffix in [('pics/misc', 'png'), ('palettes', 'pal')]:
        rel = Path('graphics/object_events')/folder
        (ROOT/rel/f'sevii_boat.{suffix}').write_bytes((source/rel/f'seagallop.{suffix}').read_bytes())
    source_enums = {v:k for k,v in enum_values(source/'include/constants/metatile_behaviors.h').items()}
    target_enums = enum_values(ROOT/'include/constants/metatile_behaviors.h')
    layouts = {x['id']:x for x in json.loads((source/'data/layouts/layouts.json').read_text())['layouts']}
    headers = (source/'src/data/tilesets/headers.h').read_text()
    graphics = (source/'src/data/tilesets/graphics.h').read_text()
    manifest = {'source': 'https://github.com/eonlynx/pokecrossroads',
                'commit': 'e05c82865d38a6638173fd30b2c830d1250aa50d', 'groups': {}}
    generated_graphics, generated_metas, generated_headers, generated_anims = [], [], [], []
    generated_layouts = []
    for group, names in GROUPS.items():
        ls = [layouts[json.loads((source/'data/maps'/n/'map.json').read_text())['layout']] for n in names]
        paths = []
        for key in ('primary_tileset','secondary_tileset'):
            h = re.search(r'const struct Tileset '+ls[0][key]+r'\s*=\s*\{(.*?)\};', headers, re.S)[1]
            sym = re.search(r'\.tiles = (\w+)', h)[1]
            paths.append(source / Path(re.search(sym+r'\[\] = INCBIN_U32\("([^"]+)', graphics)[1]).parent)
        primary, secondary = paths
        orig_metas = [read_words(p/'metatiles.bin') for p in paths]
        orig_attrs = [read_words(p/'metatile_attributes.bin', 'I') for p in paths]
        orig_tiles = tiles_from_png(primary/'tiles.png')[:640] + tiles_from_png(secondary/'tiles.png')
        # Animated FRLG slots contain placeholders in tiles.png. Bake frame zero;
        # water animation is generated separately below from these same mappings.
        if group in ('Village','Harbor'):
            for start, folder in [(416,'water_current_landwatersedge'), (464,'sandwatersedge'), (508,'flower')]:
                frame = primary/'anim'/folder/'0.png'
                if frame.exists():
                    ft = tiles_from_png(frame)
                    orig_tiles[start:start+len(ft)] = ft
        used = {0}
        for l in ls:
            for k in ('blockdata_filepath','border_filepath'):
                used.update(w & 1023 for w in read_words(source/l[k]))
        reserved = {}
        if group == 'Center':
            used.update((0x62,0x63))
            reserved = {0x62:4, 0x63:5}  # Emerald's standard PC animation IDs.
        if group == 'Village':
            reserved = {0x297:384, 0x2eb:385}
        mapping = dict(reserved)
        free = iter(i for i in range(512) if i not in reserved.values())
        for old in sorted(used):
            if old not in mapping:
                mapping[old] = next(free)
        tile_ids = sorted({entry & 1023 for old in used
                          for entry in orig_metas[old>=640][(old if old<640 else old-640)*8: (old if old<640 else old-640)*8+8]})
        assert len(tile_ids) <= 512, (group, len(tile_ids))
        tilemap = {old:i for i,old in enumerate(tile_ids)}
        metas, attrs = [0]*4096, [0]*512
        behavior_map = {}
        for old, new in mapping.items():
            bank, index = (0,old) if old<640 else (1,old-640)
            entries = orig_metas[bank][index*8:index*8+8]
            metas[new*8:new*8+8] = [(e & ~1023)|tilemap[e&1023] for e in entries]
            a = orig_attrs[bank][index]
            behavior = source_enums[a&511]
            converted = BEHAVIOR_OVERRIDES.get(behavior, behavior)
            assert converted in target_enums, (group, behavior)
            attrs[new] = target_enums[converted] | (((a>>29)&3)<<12)
            behavior_map[behavior] = converted
        rel = Path('data/tilesets/primary')/('sevii_'+group.lower())
        dest = ROOT/rel
        (dest/'palettes').mkdir(parents=True, exist_ok=True)
        write_tile_png(dest/'tiles.png', [orig_tiles[i] for i in tile_ids])
        write_words(dest/'metatiles.bin', metas)
        write_words(dest/'metatile_attributes.bin', attrs)
        anim_calls = []
        if group in ('Village','Harbor'):
            for start, count, folder, rate in [(416,48,'water_current_landwatersedge',16), (464,18,'sandwatersedge',8)]:
                subset = [i for i in tile_ids if start <= i < start+count]
                if not subset:
                    continue
                first = tilemap[subset[0]]
                assert [tilemap[i] for i in subset] == list(range(first,first+len(subset)))
                adir = dest/'anim'/folder
                adir.mkdir(parents=True,exist_ok=True)
                sym = f'sSevii{group}_{folder}'
                for frame in range(8):
                    frame_tiles = tiles_from_png(primary/'anim'/folder/f'{frame}.png')
                    im = Image.new('P',(128,((len(subset)+15)//16)*8))
                    im.putpalette([v for i in range(256) for v in (i,i,i)])
                    for j,i in enumerate(subset):
                        im.paste(frame_tiles[i-start],((j%16)*8,(j//16)*8))
                    im.save(adir/f'{frame}.png',bits=4)
                    generated_anims.append(f'static const u16 {sym}{frame}[] = INCBIN_U16("{rel}/anim/{folder}/{frame}.4bpp");')
                generated_anims.append(f'static const u16 *const {sym}[] = {{'+', '.join(sym+str(i) for i in range(8))+'};')
                anim_calls += [f'    if (timer % {rate} == 0)',f'        AppendTilesetAnimToBuffer({sym}[(timer / {rate}) % 8], (u16 *)(BG_VRAM + {first} * TILE_SIZE_4BPP), {len(subset)} * TILE_SIZE_4BPP);']
            generated_anims += [f'static void TilesetAnim_Sevii{group}(u16 timer)', '{',*anim_calls,'}',
                f'void InitTilesetAnim_Sevii{group}(void)', '{',
                '    sPrimaryTilesetAnimCounter = 0;', '    sPrimaryTilesetAnimCounterMax = 128;',
                f'    sPrimaryTilesetAnimCallback = TilesetAnim_Sevii{group};','}']
        for i in range(16):
            p = (primary if i<7 else secondary)/'palettes'/f'{i:02}.pal'
            (dest/'palettes'/f'{i:02}.pal').write_bytes(p.read_bytes())
        symbol = 'Sevii'+group
        generated_graphics += [f'const u32 gTilesetTiles_{symbol}[] = INCBIN_U32("{rel}/tiles.4bpp.lz");',
                               f'const u16 gTilesetPalettes_{symbol}[][16] = {{']
        generated_graphics += [f'    INCBIN_U16("{rel}/palettes/{i:02}.gbapal"),' for i in range(16)]
        generated_graphics += ['};']
        generated_metas += [f'const u16 gMetatiles_{symbol}[] = INCBIN_U16("{rel}/metatiles.bin");',
                            f'const u16 gMetatileAttributes_{symbol}[] = INCBIN_U16("{rel}/metatile_attributes.bin");']
        for suffix, is_secondary in [('', 'FALSE'), ('Secondary', 'TRUE')]:
            generated_headers += [f'const struct Tileset gTileset_{symbol}{suffix} = {{',
                f'    .isCompressed = TRUE, .isSecondary = {is_secondary},',
                f'    .tiles = gTilesetTiles_{symbol}, .palettes = gTilesetPalettes_{symbol},',
                f'    .metatiles = gMetatiles_{symbol}, .metatileAttributes = gMetatileAttributes_{symbol},',
                '    .callback = '+(f'InitTilesetAnim_Sevii{group}' if not suffix and anim_calls else 'NULL')+',', '};']
        manifest['groups'][group] = {'tilesets':[str(p.relative_to(source)) for p in paths],
            'metatiles':mapping, 'tiles':tilemap, 'behaviors':behavior_map}
        for name,l in zip(names,ls):
            new_name = NAMES[name]
            out = ROOT/'data/layouts'/new_name
            out.mkdir(parents=True, exist_ok=True)
            for source_key, filename in [('blockdata_filepath','map.bin'), ('border_filepath','border.bin')]:
                blocks = read_words(source/l[source_key])
                converted_blocks = [(w&~1023)|mapping[w&1023] for w in blocks]
                if filename == 'map.bin' and name.endswith('PokemonCenter_2F_Frlg'):
                    # The FRLG link rooms are outside this first port's scope.
                    for x,y in [(5,1),(9,1)]:
                        converted_blocks[y*l['width']+x] |= 0xC00
                write_words(out/filename, converted_blocks)
            generated_layouts.append({'id':'LAYOUT_'+re.sub(r'(?<!^)(?=[A-Z][a-z])','_',new_name).upper().replace('__','_'),
                'name':new_name+'_Layout','width':l['width'],'height':l['height'],
                'primary_tileset':'gTileset_'+symbol,'secondary_tileset':'gTileset_'+symbol+'Secondary',
                'border_filepath':f'data/layouts/{new_name}/border.bin',
                'blockdata_filepath':f'data/layouts/{new_name}/map.bin'})
    for filename, lines in [('graphics',generated_graphics),('metatiles',generated_metas),('headers',generated_headers),('anims',generated_anims)]:
        (ROOT/f'src/data/tilesets/sevii_{filename}.h').write_text('// Generated by tools/sevii/convert_tilesets.py\n'+'\n'.join(lines)+'\n')
    (ROOT/'tools/sevii/conversion.json').write_text(json.dumps(manifest,indent=2)+'\n')
    target_layouts = ROOT/'data/layouts/layouts.json'
    data = json.loads(target_layouts.read_text())
    existing = {l['id'] for l in generated_layouts}
    data['layouts'] = [l for l in data['layouts'] if l['id'] not in existing] + generated_layouts
    target_layouts.write_text(json.dumps(data,indent=2)+'\n')
    print('Converted',len(generated_layouts),'layouts with',len(GROUPS),'Emerald-compatible tileset pairs.')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source')
    main(p.parse_args().source)
