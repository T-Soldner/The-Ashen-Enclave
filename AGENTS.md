# Asset Author Credits

- Before adding new custom armor or helmets, require the user to identify the
  texture author. If omitted, ask before finalizing the asset. Do not infer the
  artist from the owner, filename, clan, Git committer, or uploader, and do not
  silently use a generic team credit as a substitute.
- Confirm separate armor and helmet authors when they differ. Preserve existing
  credits on texture updates unless the user identifies a different artist.
- The user confirmed that all current TAE jetpack work is theirs. The established
  credit name is Edonn (also known as Soldner). Keep the current jetpack credit
  "Kandosii Mod Devs and Edonn" and preserve upstream model/framework attribution.
- Existing generic or conflicting credits require user confirmation, not guesses.

# Weapon Ammunition Coverage

- When adding a new player weapon, add its usable ammunition to the restricted
  arsenal. Automatic crate additions apply only to GL and AT ammunition, not
  ordinary primary or secondary weapon magazines.
- Preserve the tins-only ammo crate design for ordinary weapon ammunition.
  The tins supply primary and secondary weapon ammunition; loose magazines are
  not needed in that crate.
  Add new arsenal-approved GL ammunition to the demolition crate and AT ammunition
  to the anti-tank crate. Preserve
  its existing approved explosives and backpack rockets; do not automatically
  expand other crate ammunition categories without a user request.
- Check arsenal ammunition coverage as part of completing each new weapon
  addition, including alternate ammunition and underbarrel launchers. Also check
  demolition/anti-tank crate coverage when the addition includes GL or AT ammunition.

# Local Mod Builds

- After changing files that ship in a PBO, check whether Arma 3 is running.
  If it is closed, rebuild and sign only the affected PBOs and install them
  with their matching signatures in the local mod's Addons folder:
  `C:\Program Files (x86)\Steam\steamapps\common\Arma 3\@The Ashen Enclave\Addons`.
  If the game is running, leave the installed files alone and report what
  needs rebuilding. Do not automatically publish to Workshop or the server.
- The launcher alone does not count as a running game. Recheck the game
  process before installing. Use AddonBuilder and DSSignFile directly from
  `D:\SteamLibrary\steamapps\common\Arma 3 Tools` with the repo's
  `TAE_build_include.lst`, the addon name as prefix, and the AshenEnclave
  signing key. Verify the installed PBO and signature against the staged pair.

# Patch and Release Notes

- Use Major.Feature.Content.Revision. Review every player-facing change since
  the last **published** Workshop version. The highest level wins; reset lower
  fields to zero. Never renumber published releases. Bot-only changes do not count.
  - Major: fundamental overhaul or complete restructuring.
  - Feature: an entirely new gameplay system or framework.
  - Content: a clan equipment set, new faction, vehicle, weapon, specialization,
    specialization rework, framework migration, substantial content pack or new
    capability within an existing system (e.g. launching a jetpack from water).
  - Revision: fixes, balance tweaks or individual members' custom gear.
    Restoring broken vehicle countermeasures is a fix, not a new vehicle.

- Mandatory classification review before preparing or committing a Workshop
  release: follow WORKSHOP.md. Run Preview with one category per bullet. Show
  the user the published version, recommended level, proposed number and which
  changes justify it. Wait for explicit confirmation before using the review
  code with Prepare. Pass the reviewed -Bump with new -Notes. Do not treat the
  code itself as user consent.
- Reassess the complete pending entry whenever scope changes, even after a Git
  merge. Edit and stage that entry; omit -Notes and -Bump and review all bullets
  again. Promote the unpublished heading if required rather than stacking bumps.
  Keep review details out of the serialized patch notes. Classification approval
  does not authorize Git pushes or Workshop uploads.

- Use Workshop-Release.ps1 for TAE Workshop releases. Prepare locally first.
  Only run Release when the user requests a Git release to dev and main.
  Show the exact serialized notes and target before asking for separate,
  explicit Workshop approval for that package. Never treat a build, commit,
  merge, or request for notes as upload approval. Never auto-retry Publisher.

- When asked for patch notes, return only Workshop-ready mod notes with the
  serialized version number. Omit attendance bot changes, release status,
  testing, deployment details and internal cleanup with no player-facing effect.

- After every merge into main, include player-facing patch notes for the mod in
  the merge summary. Keep attendance bot changes out of the mod patch notes.
- Write straightforward, player-friendly notes that curious users can understand.
  Lead with what was added, changed or fixed and its effect in game.
- Use plain language and short bullets. Avoid internal jargon, implementation
  detail, classnames and file paths unless necessary to explain a user action.
- Keep technical validation and deployment instructions separate from the
  player-facing changelog, and distinguish source changes from actual deployment.
