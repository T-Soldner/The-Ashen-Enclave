# Specialization Arsenal test

## Tech (4 points)

Test at the Full Restricted Arsenal with Kandosii loaded. The normal arsenal
and locker require the active Tech specialization, not the MTI tech trait.
Pilot, Demolitions and Engineer alone should never grant these items.

Tech shares engineer permissions with Pilot and Demolitions, including the
Fusion Cutter secondary and all four cutter magazines. Tech alone does not
grant EOD or explosives specialist permissions.

- Buckler Shield: test small arms and heavy weapons. Deflected rockets and
  grenades can land at your feet. Do not count on it against HE cannon fire
  or armor-piercing tank rounds.
- Sonar Device: check hostile detection through cover at 19 and 21 meters.
- Wrist Rocket Launcher: guided and unguided HE wrist rockets.
- Dart Launcher: lethal Super Darts and pain-relieving Stim Darts only.

The Tech Discord role is configured.
Update Arma clients and server before issuing
certifications; an old server rejects personnel snapshots with unknown keys.
Check both launchers together and separately, a saved loadout after switching
away from Tech, and a switch with a shield deployed or wrist round loaded.

## Existing setup

The existing Restricted ACE Arsenal and Personal Arsenal Locker now filter
the TAE list. Zeus can still place Full Restricted Arsenal to use the
entire original TAE list. No box grants access to every item in loaded mods.

Export approved primary specializations and trained certifications on the attendance server:

```powershell
python .\export_specializations.py --db 'D:\TAEAttendance\data\attendance.sqlite3' --guild-id 1477486339984199932
```

Save the output as `config.cpp` in a private addon source folder, pack it,
and load the PBO on the Arma server with `-serverMod`. Do not commit or
distribute the export, or include it in the client-downloaded mission.
Refresh the export after assignment changes and restart the mission to load
it. In a test without the assignment addon, everyone gets the default kit.
Rebuild the private PBO with the updated exporter before testing the menu.
An older export only allows toggling the originally assigned specializations.

Use **Manage Specializations** at the Specialization Gonk. The server validates
the selection against the player's certifications and the 10-point cap.
Selections are kept for the current mission, including respawns, and do not
change Discord roles or the database. A changed selection removes the equipped
primary weapon and backpack and clears all three worn containers.

Standard Equipment is implicit. Both old pilot records export as a single 8-point
Pilot assignment, without Communications. This export does not modify
Discord roles or the attendance database.

Check the same crate and locker with Edonn, a Pilot, and a member with only Standard Equipment. Verify
that the Gonk shows their own assignments, that they share the baseline
and AT/Lancer ammo, and that only Edonn can take LR packs. Test Grenadier
rounds and the two Medic-only items separately. The old Trait Gonk remains
functional but has no effect on specialization Arsenal access.
