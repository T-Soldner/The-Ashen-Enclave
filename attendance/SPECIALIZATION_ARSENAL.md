# Specialization Arsenal test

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
the selection against the player's certifications and the 9-point cap.
Selections are kept for the current mission, including respawns, and do not
change Discord roles or the database. A changed selection removes the equipped
primary weapon and backpack and clears all three worn containers.

Rifleman is implicit. Both old pilot records export as a single 9-point
Pilot assignment, without Communications. This export does not modify
Discord roles or the attendance database.

Check the same crate and locker with Edonn, a Pilot, and a Rifleman. Verify
that the Gonk shows their own assignments, that they share the baseline
and AT/Lancer ammo, and that only Edonn can take LR packs. Test Grenadier
rounds and the two Medic-only items separately. The old Trait Gonk remains
functional but has no effect on specialization Arsenal access.
