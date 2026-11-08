# KIT_V2: what the kit agent changed (read before building a v2 scene)

Owner: kit agent (`saraighat_kit.py`, `saraighat_look.py`, `crowd.py`, `kit_lineup.py`). Everything old still works; scenes get the
better figures automatically. Always import the live files (`import saraighat_kit as sk`, `import crowd`, `import saraighat_look as look`).
Status: **v2.4b published (hero close-up tier)**; v2.3 content:: figures, named characters, actions with elbow/knee bends, props, ragged crowds, soft dust, gun effects, fleets, depth of field.

## 1. Figures (all existing figure calls are upgraded in place)
- Heads about 1.28x (was 1.08), big dark eyes, bold brows and moustaches, turbans 16% wider and lower, limbs 1.2x thicker. Same pose names,
  same part layout for `make_walker_as` / `kit.make_walker`.
- New kinds for `kit.make_figure` / `make_walker_as` / `make_actor`: `"uncle"`, `"envoy"` (Lachit jacket cut).
- `make_royal_umbrella(name, coll, h, r, colour="white"|"red")`: new `colour`.
- `make_mounted(..., blanket=None)`: new `blanket`; rider `"mughal"` = green-coated lancer with a green pennon.
- `make_lachit_sick(..., shawl=True, pale=True)`: pale-skinned, wrapped in a blue-grey shawl.
- `make_walker_as(...)` now returns a `Rig` (still unpacks as `root, parts`; arms are now children of `body`, so they follow its bob/lean).

## 2. Named characters (one function each; static mesh; `pose` = any `kit.POSES` name; `rig=True` returns a posable Rig)
| function | who |
|---|---|
| `make_lachit(name, coll, pose="stand", sick=False, sword=True, seed=1, rig=False)` | Lachit: lean, moustache, white jacket, red sash, white turban with a red band, gold-handled sword. `sick=True` = lying pale on a mat under a shawl |
| `make_king(name, coll, pose="stand", umbrella=False, armed=True, rig=False)` | Chakradhwaj Singha; `umbrella=True` puts the red royal umbrella on a pole behind him |
| `make_ram_singh(name, coll, mounted=True, pose="stand", coat="horse_white", rig=False)` | Ram Singh on a white horse (one mesh) or on foot (`mounted=False`) |
| `make_uncle(name, coll, pose="stand", armed=False, rig=False)` | Lachit's uncle (S18): older, grey moustache and brows, plain white, cream sash |
| `make_envoy(name, coll, pose="stand", rig=False)` | the king's envoy (S20): gold trim, pale-gold shawl, heavy black moustache |
| `make_atan(...)`, `make_udayaditya(...)` | Atan Burhagohain (grey beard, red-edged vest), Prince Udayaditya (pale gold) |
| `make_ahom_soldier(name, coll, pose, armed, seed, rig)`, `make_ahom_rower(name, coll, pose="row", ...)` | generic Ahom foot / rower |
| `make_mughal_soldier(...)`, `make_rajput_foot(...)` | Mughal musketeer (green coat, white sash, green turban, beard), Rajput foot (saffron) |
| `make_rajput_horseman(name, coll, coat, rig)`, `make_mughal_horseman(...)` | cavalry (one mesh, or Rig for gallop) |

Already there: `make_noble` (4 faces), `make_worker`, `make_munawwar`, `make_horse`, `make_mounted`, boats, props.

## 2b. v2.3 changes
- **Bends:** rigs from `make_actor` / `make_*(rig=True)` now have forearm and shin parts (`armL_lo armR_lo legL_lo legR_lo`, children of the arms and
  legs; horses get `FL_lo FR_lo HL_lo HR_lo` knees). walk, march, run, carry, row, dig, climb, plead, argue, wipe_brow, raise_sword and the
  horse gallop / trot now bend elbows and knees. `make_actor(..., bends=False)` and `make_walker_as` keep the old 5-part rig (use these if
  your code hides / keys parts by name). Iterate `rig.parts.values()` (not fixed names) when hiding or cloning a rig.
- **Uncle / prince:** `make_uncle` stoops (pose `stand_old`), grey brows and a fuller grey moustache, plain white turban, cream sash, no gold. Udayaditya
  stays slim and royal (pale gold, gold-banded turban with a jewel and plume).
- **Sick Lachit:** `make_lachit(name, coll, sick=True, pose="recline")` (or `make_lachit_sick(..., pose="recline")`): half sitting on two bolsters,
  shawl wrapped round the shoulders, hands in his lap. Default pose is still lying flat.
- **Gun effects:** `make_muzzle_flash(name, coll, scale)` + `animate_muzzle_flash(flash, frames, dur=4)` (emissive, a few frames);
  `make_smoke_puff(name, coll, dark=False)`; `animate_smoke_burst(coll, origin, direction, f0, n, size, life, drift, dark)` (puffs burst, balloon,
  slow, drift and shrink away); `fire_gun(coll, muzzle, direction, frame, size)` does flash + smoke in one call (size 1 musket, 3-5 ship cannon).
- **Crowds:** `formation(..., ragged=1.0)` loosens ranks (uneven gaps, shifted ranks, missing men, stragglers, short last rank, more position and facing
  jitter; `ragged=0` = old grid). Ahom figures now show a red cap top and red cross-belt (red dots from above) and 7% carry red flags.
  Knees and elbows bend in the crowd figures too. `dust_trail` / `move_formation(dust=True)` is now a soft, low, continuous cloud of many small
  overlapping semi-transparent puffs with noise that grow and shrink away.

## 2c. v2.4 HERO tier (close-ups; crowds and H shots keep the old look)
Add `hero=True` (and optionally `face=`) to any named or generic figure function: `make_lachit`, `make_king`, `make_ram_singh(mounted=False|True)`,
`make_uncle`, `make_envoy`, `make_atan`, `make_udayaditya`, `make_ahom_soldier`, `make_ahom_rower`, `make_mughal_soldier`, `make_rajput_foot`,
`make_rajput_horseman`, `make_mughal_horseman`, `make_noble(..., hero=True)`, `make_actor(name, coll, kind, ..., hero=True, face=...)`,
`make_mounted(..., hero=True)`. Default `hero=False`, so nothing already built changes. `with sk.hero_mode(True, "calm"): ...` does the same for any
draw call. What changes: head 1.15x (was 1.28), visible neck, rounded skull and jaw, nose, **eyes with sclera, iris and an upper lid**, thin brows, lip
line, moustache and beard shaped per character; a rounded chest with waist taper and a shoulder yoke (no puffed sleeves), slimmer tapered arms with elbows
and knees that bend (rigs), mitten hands with a thumb and curled fingers; tapered short sleeves; a smaller, rounder turban.
- `face=`: `"auto"` (stern for Lachit, neutral otherwise), `"neutral" "sick" "stern" "pleading" "calm" "shut" "speak"` (mouth open: arguing, calling out),
  `"plead_open"`. `sick` = heavy lids, brows raised at the inner ends, shadows under the eyes, drooping mouth.
- Ram Singh hero: saffron coat over a cream under-robe, gold collar, borders, cream front panel on the skirt. Envoy hero: a thin folded pale-gold band with a
  gold edge over one shoulder and down the back. Uncle hero: stooped (`stand_old`), grey brows and moustache, plain white, thin grey shawl band.
- **Sick Lachit**: `make_lachit(name, coll, sick=True, pose="lie", hero=True, face="sick")`: on his back, head on a bolster, turned a little (toward +X of the
  mat, i.e. the viewer's side when you rotate him -90 degrees as in S01), pale with a slight sweaty sheen, half-shut eyes, and a **draped, faceted shawl**
  (child `<name>_Shawl`) covering him from chest to feet with border stripes and folds; sword beside him. `pose="recline"` = propped about 30 degrees on bolsters,
  shawl wrapped round the chest and over the legs. `sk.animate_action(sick, "breathe", f0, f1)` (or `animate_breathing`) = slow chest rise (the shawl swells).
- Attendants: `make_actor(name, coll, "ahom", armed=False, pose="kneel_tend", hero=True, face="calm")` + `animate_action(a, "wipe_brow", ...)`;
  `pose="sit_bowl"` for the bowl holder.
- New poses: `desk_bow` (cross-legged, head bowed, face still visible, left hand to the brow, right hand forward on the desk), `stand_old`, `recline`.
  `bow_head` is deeper (lean 0.7 rad x amp, head and shoulders drop; use amp 1.3 for a deep bow).
- The horse head and neck (all horses, `make_horse`, `make_horse_rig`, `make_mounted`): longer neck, head lower and to the side, so a rider's chest and
  face stay visible from a front three-quarter camera.
- Lineup: `LINEUP_RES=1280x720 bash bl.sh -b -P kit_lineup.py -- hh_lachit hh_lachit_face hh_lying hh_attend hh_desk hh_bow hh_ramhorse ...`.

## 2d. v2.5 relaxed standing + hengdang
- Hero standing figures (`hero=True`, pose "stand") use pose `stand_relaxed`: soft elbows, hips tilted with weight on one leg, left knee eased, small head tilt and turn, curled fingers. `animate_action(rig, "idle", ...)` now gives a visible breathing and weight sway (hips, shoulders, elbows, knee).
- `make_hengdang(name, coll, scabbard=False, length=0.9)`: curved single-edged blade, gold guard and handle, red-cloth wrapped grip, gold pommel; `scabbard=True` = sheathed (dark sheath, gold throat and tip). Lachit (`hero=True`, armed) carries the curved hengdang.

## 3. Actions
```python
rig = sk.make_lachit("Lachit", coll, rig=True)          # or sk.make_actor(name, coll, kind, seed, armed, pose)
root, parts = rig                                      # a Rig unpacks like the old walker; rig.root, rig.parts, rig.kind
sk.animate_action(rig, "raise_sword", 120, 160)         # keys the limbs / body
sk.animate_walk_path(rig, [(0, 0), (12, 0), (12, 9)], 1, 200, action="walk")   # travel + matched stride
```
| function | use |
|---|---|
| `make_actor(name, coll, kind, seed=0, armed=True, pose="stand")` | posable figure; `pose` is the rest pose (also kneel, plead, sit_cross, row, carry, dig ...). Returns a `Rig` |
| `make_horse_rig(name, coll, coat, seed, tack, blanket)`, `make_mounted_rig(name, coll, rider, coat, seed, armed, blanket)` | horse (and rider) with four moving legs; rider in `rig.parts["rider"]` |
| `animate_action(rig, action, f0, f1, speed=1.0, phase=0.0, amp=1.0, ease=8, keep_end=True)` | key an action. Figures: `idle walk march run carry row dig climb wipe_brow wave_banner argue plead` (loops) and `raise_sword bow_head point kneel_down offer salute` (one-shots that hold; `offer` = both arms forward to hand over the sword). Horses: `gallop trot walk idle`. `phase` 0..1 offsets the cycle |
| `animate_move(rig, points, f0, f1, ground=None, turn=8)` | root travels the waypoints at constant speed, facing along each leg |
| `animate_walk_path(rig, points, f0, f1, action="walk", ground=None, stride=None, phase=0, amp=1)` | `animate_move` + the limb action with its cycle matched to ground speed (also `march run carry` and horse `gallop trot walk`) |
| `give_prop(rig, prop, hand="armR", colour="flag_red", h=3.2)` | put a `banner` (plain flag, `flag_red` / `flag_green`), `spear`, `torch` (lit), `scroll` or `staff` in a hand; it moves with the arm. Use `hand="armL"` for an armed figure (the sword is in `armR`) |
| `clone_rig(rig, name, coll=None)` | linked duplicate of a Rig (props and rider included, meshes shared): hundreds of hero-level figures for almost nothing |
| `animate_flag(ob, f0, f1, amp=0.06, period=44, phase=0)` | breeze on a kit banner / pennant / umbrella pole (sways, cloth pulses) |
| `make_noble(..., rig=True)` | the court nobles as Rigs too |
| `animate_boat_rowing(boat, oars, f0, f1, period=40, phase=0, rock=0.2)` | oars sweep in time AND seated rowers rock with the stroke (`boat, oars = make_ahom_boat(...)`) |

Rest-pose notes: `row` needs a rig made with `pose="row"`, `dig` with `pose="dig"` (hoe included), `carry` with `pose="carry"` (basket
included), `wipe_brow` with `pose="kneel_tend"`, `plead` with `pose="plead"`. `kneel_down` works on a standing rig.

## 4. Crowds (`crowd.py`, usage docstring at the top of the file)
- `formation(coll, kind, rows, cols, spacing, origin, heading, jitter, seed, action=None, f0, f1, name, points, ground, scale, phase_spread, banners, speed)`:
  a block as ONE object. Kinds `ahom mughal rajput worker ahom_cav mughal_cav rajput_cav`. Actions `idle march walk run dig carry trot gallop`.
  About 200-250 triangles per foot figure, 340 mounted: 2000 figures render in seconds. `banners=0.04` = share of flag bearers (red for
  Ahom, green for Mughal / Rajput) so a block reads as a faction from high up. `scale=1.3` makes figures read from H shots.
- `move_formation(form, points, f0, f1, dust=False, ground=None, stride=None)`: the block marches or charges along waypoints, stepping only
  while it moves, optional dust trail.
- `fleet(coll, kind="ahom"|"mughal", n, origin, heading, spacing, cols, jitter, seed, f0, f1, path=None, length, period)`: n rowing boats
  (linked duplicates, oars sweep, rowers rock, gentle rocking); `path` moves the whole fleet.
- `dust_trail(coll, points, f0, f1, half_w=0.6, behind=1.5, density=1.0)`: soft semi-transparent dust puffs along a path (one hero horse: default;
  an army: pass its half width). `move_formation(..., dust=True)` calls it for you.
- `fleet(...)`: `path` is in WORLD coordinates (the fleet centre's waypoints); boats keep their layout and face along the path.
- `heading_to(p0, p1)`: rot_z facing from p0 to p1. `set_moving(form, frame, on)`: switch a block between stepping and standing.

## 5. Depth of field (`saraighat_look.dof`)
`look.dof(cam, target=None, distance=None, fstop=1.2)`: target = world position or object. Use fstop 0.8-1.4 on H shots (tilt-shift toy look)
and 2-4 on G shots. The physical f-stop is solved from the focus distance so the blur looks the same at 5 m and 100 m. Call it after the
camera is placed. `apply()` and the grade are unchanged.

## 6. Lineup and review
`bash bl.sh -b -P kit_lineup.py -- cast factions riders actions_f13 crowd_H ...` (stills in `renders/stills/kit_*.jpg`);
`python kit_compare.py NAME stillA stillB -- cast/Lachit_Borphukan.jpeg competitor/c_410.jpg` (sheet in `renders/compare/`).
