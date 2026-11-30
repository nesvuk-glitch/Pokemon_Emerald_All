# One Island: first Sevii milestone

A new sailor at Lilycove Harbor (map position 5, 12) offers passage to One Island
after `FLAG_SYS_GAME_CLEAR` is set. Before the League, he explains when the route
opens. The sailor at One Island's harbor provides the return trip. Both journeys
ask for confirmation, cost nothing, and require no event ticket.

This port includes six maps: the village, harbor, two houses, and both floors of
the Pokémon Network Center. Healing, PC storage, building doors, stair transitions,
and water animation work. Existing Lilycove ferry events keep their scripts and
object order. Dialogues use English, matching this project's current language.

![One Island in the compiled game](sevii/village.png)

![Arrival at the harbor](sevii/harbor.png)

## Source and credits

Map geometry, FRLG-style tiles, palettes, water frames, door frames, and the
Seagallop sprite come from **eonlynx and the Pokémon Crossroads contributors**:

- Repository: <https://github.com/eonlynx/pokecrossroads>
- Pinned revision: `e05c82865d38a6638173fd30b2c830d1250aa50d` (Beta 1.4).
- Source maps: `OneIsland_Frlg`, `OneIsland_Harbor_Frlg`,
  `OneIsland_House1_Frlg`, `OneIsland_House2_Frlg`,
  `OneIsland_PokemonCenter_1F_Frlg`, `OneIsland_PokemonCenter_2F_Frlg`.
- Original games and artwork: Game Freak / Nintendo / The Pokémon Company;
  decompilation foundations: pret and the pokeemerald-expansion contributors.

The port uses existing Emerald NPC sprites and the destination project's engine.
Hoenn travel and simplified island dialogues are maintained locally. Crossroads'
progression, save structures, regional mechanics, and story scripts are not merged.

## Conversion and regeneration

FRLG source tilesets use a different primary-bank split and attribute format.
`tools/sevii/convert_tilesets.py` compacts only the required graphics into Emerald's
512-tile primary bank and translates metatile behaviors by name. It preserves
palette indices, tile flips, layering, collision, and elevation. The paired secondary
tileset supplies the remaining map palettes.

With Python 3 and Pillow installed, check out the pinned Crossroads revision and run:

```sh
python3 tools/sevii/convert_tilesets.py ../pokecrossroads-reference
python3 tools/sevii/validate.py ../pokecrossroads-reference
make -j4
```

The converter generates the four tileset pairs, six layout binaries, graphics
includes, animated water, padded door frames, boat graphics, and the mapping
manifest `tools/sevii/conversion.json`. Hand-written `map.json` events and
`scripts.inc` are deliberately maintained separately. Build with the project's
documented agbcc toolchain, as described in `INSTALL.md`.

Specific adaptations:

- PC off/on metatiles retain Emerald's reserved IDs 4/5.
- House and Center door animations draw only the lower 16×16 block, preserving
  the FRLG facade above. Door selection is scoped to the new village tileset.
- Escalators use fade transitions; Emerald's moving escalator animation assumes
  different tiles and would overwrite these stairs.
- The nurse heals with a fade and healing fanfare. The FRLG healing-machine
  animation is not ported.
- Two exits to unported multiplayer rooms on the second floor are blocked.
  Receptionists explain that services are being prepared. Hoenn's existing
  multiplayer facilities are unaffected.
- New map groups, layout IDs and the healing location are appended; existing IDs
  and save structures stay unchanged. Boat graphics occupy an unused object ID.
- The healing location is set on entering the Center. Island scripts do not set
  or clear story flags, write story variables, or initialize roaming Pokémon.

## Validation performed

Compiled successfully with agbcc and ARM binutils. The linked ROM uses
16,260,068 bytes of the 32 MiB ROM region.

Actual emulation used **mGBA 0.10.5**. A separate test copy skipped the introduction
and supplied a party/League flag to reach the new area quickly; those shortcuts
are not part of the production sources or ROM. An in-game save created on One
Island was then loaded through Continue in the normal compiled ROM.

| Check | Result |
| --- | --- |
| Ferry before League | Blocked with explanatory dialogue |
| Ferry after League and cancellation | Arrival works; cancelling stays in Hoenn |
| Return to Lilycove | Returns to the original harbor |
| Harbor ↔ village | Traversable |
| House and Center entrances | Enterable with the imported graphics |
| Center staircase, both directions | Works |
| Nurse healing | Injured party Pokémon restored to full HP |
| PC and box interface | Opens the existing storage system |
| Save on One Island, reset, Continue | Resumes on the island in the normal ROM |
| Source-to-port validation | Pixels, palettes, tile flips, map blocks and reciprocal warps pass |
| Existing map/layout IDs and harbor events | Preserved |

The screenshots are emulator captures, enlarged with nearest-neighbor scaling.
The source validator checks collision/elevation against Crossroads, allowing only
the two intentionally closed multiplayer exits. It also checks that the new
scripts do not change progression flags/variables or initialize roamers.

This is a focused smoke test of the new area, not a full playthrough or a blanket
guarantee for every existing save, follower, multiplayer, or challenge-mode setting.

## Remaining work

Only the One Island settlement is included. Kindle Road, Treasure Beach, Mt. Ember,
the six other islands, wild encounters, Celio's Ruby/Sapphire quests and the Sevii
world map are future milestones. Village route connections are absent for now.
The earlier standalone Myokara/lighthouse ROM edits are not part of this source port.
