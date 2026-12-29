# Current Discord Commands

This replaces the command paths shown in older setup notes. The bot registers
the new layout when it restarts; existing database records and button IDs are
unchanged. The old paths are not retained as duplicate aliases.

## Members

- `/tae help`: private guide, including staff commands appropriate to your roles.
- `/tae status`: attendance, account link, rank, primary points and other certifications.
- `/tae reserve`: choose immediate entry or request staff approval to return as a Freelancer.
- `/tae register`: fallback SteamID submission for staff approval.
- `/tae clan-apply`: apply to Acklay, Rook, Kell or Shyyyo.

## Everyday Staff Tools

- `/tae-admin dashboard`: private menu, available for five minutes. Open it again to refresh. Actions depend on your current roles.
  - Personnel: look up attendance and training, edit training, transfer, manage Reserve or archive a member.
  - Operations: recap, credit settings, missed operations, absence posts and live finalization.
  - Leave of absence: list, refresh or decide LOAs. Filter the list by pending status, date and page.
  - Sync and review: roster and training, attendance, rank and name review, promotion previews and health.
- `/tae-admin transfer`: manually move a House Karr member to Acklay, Rook, Kell,
  Shyyyo or Freelancers; Administrator and a reason are required.
- `/tae-admin training edit`: edit qualifications and primary roles.

Training still permits administrators, Clan Leaders, Seconds and Combat Advisors.
Pilot changes still require an administrator or Shyyyo's Clan Leader.
The staff root is not globally Administrator-only, because that would exclude
authorized trainers. Individual command handlers enforce their existing checks.
Discord integration-level custom restrictions can still hide a root from trainers;
review those if a permitted trainer cannot see the new training path.

Transfers are never triggered by inactivity or missed operations. A group change
removes previous clan/Freelancer membership and Clan Leader/Second roles; a
same-group no-op preserves leadership. Clan caps still apply, including places
reserved by uncertain decisions. Rank, nickname, House Karr membership,
attendance and qualifications are not changed. Successful transfers refresh the
roster automatically and close older pending clan applications. The reason and
role changes are recorded locally. A partial failure is held for reconciliation,
not blindly repeated. Transfers require the existing --enable-clan-training flag.

## Maintenance / Recovery

Use buttons for routine link, member-application and clan-application decisions.
Open `/tae-maintenance dashboard` for:
- Applications and clans: pending requests, review, application role checks. Enter a reason when denying.
- Account links and Sheets: pending account requests, approval, rejection, binding and initialization.
- Diagnostics: workflow status, live check, roster check and personnel check.
- Panels and posts: application panel, ticket panel in the current channel, and About Us publishing or editing.

The historical training import commands are retired. The original data and import code remain.
Direct sync shortcuts:
- `/tae-maintenance sheets sync`: preview by default, confirm to export attendance.
- `/tae-maintenance roster-sync`: preview the Unit Roster and training Sheet. Review the JSON before confirming within 15 minutes. Admin previews include `discord_roles`: live primary roles replace stored primaries, adding missing qualifications without removing training history. With Reserve enabled, linked active reservists with one eligible rank are suspended and their rank saved. Held entries require staff review. Confirmation can replace reviewed manual changes on the active roster and training tabs. Trainers without Administrator only sync Sheets. Ordinary attendance sync does not import training.
- Approve returns under `/tae-admin dashboard` > Personnel > Reserve transfer or return. Returning restores rank and Freelancer, not clan leadership.
- Closing tickets requires Manage Roles in the open ticket for the opener write lock. Admins should stop posting during close. A changed final message stops deletion; check for a partial archive before retrying.
- `/tae-admin review [member]`: audit Discord rank roles and nickname prefixes against starting totals plus finalized attendance. Omit member for everyone. Selecting one member offers private approve/deny/correct controls in live mode: approval updates BOTH the eligible rank role and nickname. Attendance totals and unrelated roles stay unchanged. Never demotes; missing/conflicting roles and uncertain earlier edits need manual review. Appointed ranks stay protected. Historical corrections do not send promotion announcements.
- Last-four attendance and four-consecutive-miss alerts use MAIN operations only. Fun operations still add attended credits to lifetime totals and promotion eligibility, but neither add to nor reset the main-operation absence streak. Accepted LOAs continue to excuse main operations without increasing attended totals. Existing finalized credits are preserved.
- Recap and Promotion Preview: read-only operation/promotion previews. Recap, finalize, and LOA dates accept `YYYY-MM-DD`, month-first slash dates (`11/14/2026` or `11/14/26`), and written dates (`Nov 14, 26` or `14 November 2026`). Two-digit years mean 2000-2099. LOAs still accept `MM/DD` when the posting year is unambiguous and support inclusive ranges such as `Nov 14, 26 to 21 November 2026`.
- The bot listens for new LOA posts while online and updates tracked posts on live edits/deletions. It does not scan channel history. Use LOA Refresh with the message ID to explicitly import an older or missed post. Existing records are preserved.
- A qualifying operation held for LOA or evidence review gets one automatic notice in bot-spam. Finalized recaps are posted separately.
- Finalized operations post a **Review ranks and names** button in bot-spam with the same attendance-based per-person approval. WC/RM remain protected. Failed/uncertain edits require receipt review, not blind retry. Existing recap messages are not rewritten; new recaps/previews use current Discord names.
- Administrators: **/tae-admin dashboard > Operations > Operation credit**. Choose **Schedule fun op** or **Cancel fun op**, enter the Eastern date, and leave session blank. One date only, 7-10 PM Eastern. Make changes before 7 PM. Cancellation clears that fun op's double credit. On off days enable `TAEAttendance_manual = true;` on the server for the full window, then set it back to false. Scheduling does not start logging or announce an event.
- **Mark holiday** makes the date's scheduled operations optional. Qualifying attendees earn credit; no misses or last-four entries. The promotion forecast can still post, but the scheduled attendance preview is skipped. Choose **Clear holiday** to undo it before finalization.
- Personnel > Archive member: explicit member deactivation with preserved history.
- `/tae-admin op-credit day:YYYY-MM-DD action:Set double credit session:Main operation` (administrators only): qualifying attendees earn two credits for that operation. Choose **Clear double credit** to undo it before finalization. Misses, LOAs, and last-four windows are unchanged.
- With roster scanning and bot-spam configured, a tracked member leaving Discord posts an **Archive member** button in bot-spam. Only admins can use it, and it refuses to archive someone who has rejoined. For older departures, use roster-check and archive-member.

Maintenance retains existing permissions: trainers may roster-sync; own-clan
leaders may inspect/review their clan applications; Recruitment Officers may
application-review/application-role-check. Other maintenance tools require admins.
Every command retains the configured-server guard and existing opt-in flags.

## Updating The Server

Stop the bot, copy the updated finalized service bundle including `staff_dashboard.py`, verify discord.py >=2.6.4, run the bot `--check`,
then restart it. The existing startup arguments, saved credentials, background
tasks and database do not need resetting. Discord may need a client refresh to
show the synchronized commands. No addon rebuild is needed just for command moves.
The automatic identity-detection feature separately needs its updated server-only
addon and `--enable-link-queue`; rearranging commands does not enable that flag.
