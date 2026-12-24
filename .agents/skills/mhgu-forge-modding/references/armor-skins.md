# Armor mods and skins

Skin Loader is the worked example (`mods/skin-loader/`: `src/hooks.rs`, `core/src/convert.rs`, `scripts/make_skin.py`). The game's side is in `mhgu-understanding` [Hunter armor](../../mhgu-understanding/references/armor-models.md).

- An armor mod's download usually holds these same five archives at `romfs/nativeNX/arc/player/com/f/NNN/` (replacing an existing armor's look), sometimes an `exefs` IPS too. Its entries keep the `plNNN` names.
## Where an installed skin lives

Look under romfs/nativeNX/arc/ for skins/ (hunter armor or bundled weapons), weaponskins/ and palicoskins/.
Check all three independently. A converted archive in the save is a cache, separate from those inputs.
The mod folder's name belongs to the user and can vary. Eden and Ryubing
carry `22_skin-loader-skins`, MHGURecomp carries `skin-loader-skins`. So search that path under every mod folder,
never one hardcoded folder name. Part archives and `skin.json`: [Skin Loader paths](../../../../mods/skin-loader/docs/worked/skin-loader.md).

## Renaming an armor mod's files (the converter rule)

Checked with `make_skin.py` on 18 real armor mods and the plugin's `core::convert` against it:

- An entry or MRL texture path matching `player\mod\[fm]\pl<digits>\[fm]_PART<digits><rest>` becomes `skins\ID\PART<rest>`, ID being the skin's short name (1 to 16 of a-z, 0-9, `-`, `_`). Skin Loader keeps the ID apart from the folder name. Anything else keeps its name (`player\mod\common\...`, a mod's own extra names such as `f_2b_leotard`). Results of 64 bytes or more do not fit the field.
- MOD files are not changed: they name their materials by `crc(name) & 0x7fffffff`, which the MRL's material table matches. Texture rows in the MRL hold paths in fixed 64-byte fields.
- Repacking: each entry is one zlib stream, unpacked size in `flags & 0x1fffffff`. A rewritten MRL can go back as stored (uncompressed) deflate blocks; other entries are copied packed. The game loads both (run).
- Keep player\\mod\\common\\ textures shared only when the unpacked bytes match the same stock path and type.
  All 116 shared entries across 22 folders under work/skin-loader/skins matched a stock copy.
  Give changed textures unique internal names and update the MRL references.
- Gender comes from the `\f\` or `\m\` in the names; an archive whose parts mix genders is not one armor.
- State the alpha mask when comparing texture brightness. With Pillow L over nonzero-alpha pixels in work/skin-loader/brightness,
  labubu.tex.dds averages 169.18 of 255 and leather.tex.dds 79.86. Including transparent pixels gives 99.65 and 76.83.
