# Automatic wearables for a test mission

Enable once for the whole mission. Players do not need to opt in individually.
At the end of the client starting-loadout setup, call:

```sqf
[player] call TAE_fnc_applyJoinWearable;
```

For a mission with no deferred loadout setup, put the call at the end of
`initPlayerLocal.sqf`. Do not add it to the respawn script.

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

Install the updated attendance exporter and run the existing TAE modlist
update. It packs both sets of mappings into `TAE_SpecializationAssignments.pbo`;
the JSON stays private on the server and is read on each update.

Unmapped players keep their starting kit. The hook only changes uniform, vest
and helmet, once per client mission. It attempts to restore the starting
loadout if the replacement cannot carry the existing gear. Verify weapons,
loaded ammo, backpack and container contents with test loadouts before wider use.
