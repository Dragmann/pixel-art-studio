# Study: Tall white-coat action sprites (star-knight transformation)

- **source**: user-provided `ref_style_sheet.png` (proportion/outline/shading/cloth motion only) + `ref_character.webp` (character design) · studied: 2026-12-26
- **true size**: 854x1277 sheet at native 1x · one idle figure measured 17x34px · **colors**: ~12 per figure · **palette saved as**: not saved (18 colours fixed by the brief, in `pixel-art/star-knight-transform/build.py`)
- **subject**: tall platformer hero in a long white coat; anime portrait of a silver-haired man in a navy-trimmed white suit

## Measurements
- proportion: head ~6px of 34px = just under 6 heads; feet spread wider than the hips
- ramps: coat 3 steps (white, pale blue, grey-violet), trousers 3 steps of blue, skin 2
- outline: 1px, one dark navy (#282858), also used between overlapping parts
- dithering: none · anti-aliasing: none seen in the sprites examined

## Observations
- White reads as white because its shadow is blue-grey and navy sits beside it, not because of extra steps.
- Lit side is the upper left; shadow falls as long vertical bands, never as a ring along the outline.
- The face is a few pixels: hair shape carries identity.
- In the arm-thrust row, the coat hem swings opposite to the arm and settles over the next frames while the feet stay planted.

## Rules to apply
- 48px figure: head 8px (y41-48), torso and jacket hem to y63, legs to y88 (legs lengthened 2px at the user's request, height unchanged); feet row and body centre never move.
- Limbs have fixed bone lengths; change only hand/foot targets.
- Three steps per material, light from the upper left; far limbs use the two darker steps.
- Separate hair / suit / armour by shadow hue (violet / grey-blue / steel) and navy seams.
- Draw no eyes (user decision, 2026-12-26): the face is plain skin with the long centre lock; face pixels stay identical under the helmet.
- Head: small and round, 9px wide and 8px tall with a narrow face, facing right like the body.
- Stance (user pose reference, 2026-12-26): relaxed, ankles 10px apart (narrowed from 14 at the user's request) with both legs angled slightly outward, narrow waist, near (right) arm hanging away from the body with a visible gap, left arm held behind the back in the suit base pose. Suit and armour share it; F24 only widens the feet.
- Cape (user request): navy with a gold hem, own layer behind the legs, forms in the F17 burst; only hem trail and lift change per frame.
- Cloth lags the body by one frame, then settles.

## Do NOT copy
- Any pixel, costume detail or pose of the sheet's character (third-party game art).
- Blood stains on the portrait's face and glove (excluded by the brief).
