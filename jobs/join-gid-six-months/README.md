# JOIN GID: "Six months" (1080×566, 29.0 s)

Source: `IMG_3276.MOV` (Drive folder 1V_umfiFCjnq8wH8AhVQvy4Q9RY4pmYS0, 4K60 HLG, 20.8 s). Not committed.

- Cut: one segment 1.85–18.0 (speech 2.0–17.8; pre-roll and the end seat shift removed). 16.2 s of talk, then the 10.5 s JOIN logo.
- Same treatment as "Sales done right": HDR tonemap, `natural_lowkey` grade, base push-in (1.3×) to frame the speaker, key words in
  #1A2421 behind him, no HUD, no duplicate white words, text SFX, dialogue `clean` EQ, the user's bgm with its 40 s hit on the logo cut.
- Black and white on the hook ("People really underestimate how much they can turn around their life"), snapping to colour with a flash
  on SIX MONTHS. Key words: UNDERESTIMATE, TURN AROUND, SIX MONTHS, EVERYTHING, AHEAD, OF EVERYONE. Stack: "Focusing on something,
  just being focused on that thing". Script word: "in six months."

## v2 (user's zip of the 28 Nov skill applied)
- Key words back to the reference red #D70C12. Tracking HUD on. Grunge JOIN GID title card (2.4 s, whoosh-impact, the music's hit lands
  here) before the JOIN logo.
- Minimal-colour `palette` (background saturation 0.35; skin protected at 0.8 and nudged 6° from orange toward rose) with the
  `soft_filmic` tone. Measured: TV saturation 0.46→0.12, skin hue 27°→20°.
- B&W comes and goes on the two crucial lines: the hook (0–5.0) and "Focusing on something, just being focused on that thing" (6.3–10.45).
  Colour snaps back on SIX MONTHS and "can change EVERYTHING".

## v3: skin matched to the user's reference still (2026-12-09)
- Grade `soft_skin` (lower contrast: contrast 0.92, gentle curve) and palette `{skin_sat 0.55, skin_hue_shift −16, skin_soften 0.18,
  skin_lift 0.03, skin_hi 38}`. Reference skin: hue 4–5°, saturation 0.20–0.33. Ours: hue 27° / 0.71 raw → 10° / 0.34, texture kept.

## v4 (2026-12-09)
- Fixed a renderer bug: the speaker was composited from the matte PNGs (old grade), so v2/v3 grade and B&W never reached him.
- Skin now matches the user's still, measured on the rendered file: hue ~3°, saturation 0.28–0.32 (reference 5° / 0.30), dimmer face,
  low-key room (`lowkey_neutral` + palette). The speaker turns fully black and white in the B&W sections.
- Music: the user's 129137.mp4 audio (music only, 42 s) from 0:00 under the whole video, fading over the logo.
