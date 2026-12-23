# Dedicated server rollout

Stop Arma before updating the private TAEPersonnel PBO and exporter together.
Start the bot first and let it complete a personnel poll before starting Arma.
The exporter keeps the two newest snapshots and retries locked files every poll.
Generation zero is personnel.txt; later generations are personnel-N.txt. Check
the highest numeric suffix against the server RPT. Keep the empty tae-block-N.txt
checkpoints (one per 64 changes) alongside snapshots for restart discovery.
Back up and restore the whole private directory together.

For gear filtering, update the bot service and private TAEPersonnel together with
public TAEObjects. Keep the existing --personnel-dir. Before opening the server,
let the bot connect and verify that each personnel row has a fifth field such
as ["mm","rook"]. Older snapshots or missing ranks give Foundling access.
Check data/join_wearables.json: personal gear uses the owner tag from the
Steam-linked TAE vest or helmet, including for matching personal jetpacks.
The specialization arsenal and wearable stands filter gear; the regular
training arsenal and pickups are unchanged. TAEGear handles alternate running.

1. Stop the server and background tasks. Back up the database, service, background.json, updater, tae.txt, launch options and current addons. Keep the old private mods for rollback.
2. Install the matching signed public TAEObjects PBO and signature on the server and test clients. Copy the separate @TAEServer folder to D:\TAEAttendance\@TAEServer. Never upload private addons or snapshots to Workshop.
3. Copy service contents into D:\TAEAttendance\service. Keep existing secrets and data, including data\join_wearables.json. Append these two items to background.json bot_args (comma after previous item):
   "--personnel-dir", "D:\\ArmA3\\A3Master\\userconfig\\TAE"
4. Give the service account write access to that folder and Arma read access. Seed from PowerShell:

    python D:\TAEAttendance\service\export_specializations.py --db D:\TAEAttendance\data\attendance.sqlite3 --guild-id 1477486339984199932 --personnel-dir D:\ArmA3\A3Master\userconfig\TAE

5. Compare and replace modlistbuilder.ps1 with the included version for future updates. In tae.txt replace BOTH old server mod entries with the following, removing duplicate launch shortcut flags. Keep unrelated mods. If allowedLoadFileExtensions is restricted, allow txt. Do not enable client file patching.

    -serverMod="D:\TAEAttendance\@TAEServer"
    -filePatching

6. Restart background tasks and server. Start a mission. Verify [TAEPersonnel] Loaded in the server RPT and check record count. Keep existing mission wearable hook. Test certified Gonk personnel view, invalid/unlinked fallback, join armor, respawn and a reversible training change. Allow about 60 seconds for both refresh cycles. A stopped exporter leaves the last file in place; check bot logs for failures. Invalid snapshots keep the previous valid roster in memory.
7. Rollback: stop both, restore previous launch options, tae.txt, updater, service and background.json, reload old private mods and matching public files, restart. Do not run both attendance addons together.

Build private addons with attendance\Build-Attendance.ps1 -IncludePersonnel -OutputMod <fresh external folder>. Normal roster updates do not require a rebuild.
