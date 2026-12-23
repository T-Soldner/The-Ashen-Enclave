# Automatic wearables

No mission script is required. Under The Ashen Enclave in CBA Addon Options,
disable Automatic armor on join before starting fixed-loadout missions.
Existing join calls share the same once-per-session guard. Do not call on respawn.

Put a private `join_wearables.json` beside the attendance database (normally
`D:\TAEAttendance\data`). Replace the placeholders with verified SteamID64
values. Each row lists uniform, vest, and helmet in that order; an empty
string leaves that slot alone.

```json
{
    "SHOGUN_STEAM_ID": ["", "", "tae_shogun_helmet"],
    "TRIMM_STEAM_ID": ["tae_uniform_black_seal", "tae_trimm_armor", "tae_trimm_helmet"]
}
```

The private personnel exporter reads this mapping on refresh. See
`attendance/SERVER_PERSONNEL.md` for the combined server setup.

Confirmed Foundlings receive the complete Foundling kit and House Karr insignia
once on join, even without a personal mapping. Only the updated exporter's
explicit third access flag enables this; fallback FD access is not sufficient.
Face and voice are unchanged. The JT-12 is issued without adding certifications.

For other ranks, unmapped players keep their starting kit. The hook only changes uniform, vest
and helmet, once per client mission. It attempts to restore the starting
loadout if the replacement cannot carry the existing gear. Verify weapons,
loaded ammo, backpack and container contents with test loadouts before wider use.
