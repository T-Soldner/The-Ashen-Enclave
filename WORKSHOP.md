# The Ashen Enclave Workshop releases

Run from PowerShell on `dev`. The destination is The Ashen Enclave, Steam
Workshop item 3690951630. The default action only previews.

## Mandatory version review

Fetch origin, confirm the last published Workshop entry and inspect all public
mod changes since that release, including any already merged into main. Stage
only intended mod files. Bot-only work does not advance the mod version.

Classify each bullet by its highest-impact change, in the same order as the
notes. The script uses these explicit categories, not keywords. The highest
level sets Major.Feature.Content.Revision and resets all lower fields.

| Level | Categories for `-Categories` | From 1.3.6.18 |
| --- | --- | --- |
| Major | `Overhaul` (fundamental restructuring) | 2.0.0.0 |
| Feature | `NewSystem`, `NewFramework` (entirely new systems) | 1.4.0.0 |
| Content | `ClanSet`, `Faction`, `Vehicle`, `Weapon`, `Specialization` (new or reworked), `Capability` (new use of an existing system), `Migration`, `ContentPack` | 1.3.7.0 |
| Revision | `Fix`, `Balance`, `IndividualGear` (one member's gear) | 1.3.6.19 |

For example, water takeoff is a new capability; restoring the Viper's flares
is a fix. A full clan kit is content even if based on a personal texture.
For a new release, preview the entire proposed entry:

```powershell
$proposal = @{
    Notes = @('Fixed a vehicle light.', 'Added a new clan armor set.')
    Categories = @('Fix', 'ClanSet')
}
.\Workshop-Release.ps1 -Action Preview @proposal
```

Show the user the published and proposed versions, level and deciding changes.
Wait for confirmation. A bare preview without categories is for inspection only.
The review code binds the version, categories, notes and staged public mod content.
It is separate from the upload approval code. Prepare requires `-Bump` with
new notes as a cross-check; it cannot override the recommendation.

```powershell
# Only after the user agrees to the classification shown by Preview:
.\Workshop-Release.ps1 -Action Prepare @proposal -Bump Content -ReviewCode 'PASTE-REVIEW-CODE'
```

If the scope changes, edit and stage the **existing unpublished** changelog
entry, not its version number. Omit `-Notes` and `-Bump`. Run Preview and
Prepare again with `-Categories` for **all** bullets and fresh confirmation.
The script recalculates from the published baseline and updates the pending
heading and TAECore header together. A pending Git release on main requires
the matching local receipt and no upload attempt. Never change published
history. If an upload result is uncertain, check Steam before proceeding.

## Release and publication

1. Close Arma before building. Preparation installs rebuilt PBOs and signatures
   locally and snapshots public files under `.codex_tmp\workshop`. Check the
   package and test in game. Release and Publish recheck the recorded review.
2. When authorized to release to Git, run `.\Workshop-Release.ps1 -Action Release`.
   It commits staged mod changes, fast-forwards dev and main on origin together,
   and prints the approval code. It does not upload to Steam.
3. Review the exact notes and package. Only after explicit Workshop approval
   for this release, use the code with
   `.\Workshop-Release.ps1 -Action Publish -Approval 'PASTE-APPROVED-CODE'`.
   Steam must be running under an account authorized to update the item.
   Check the Workshop change history afterwards. If Publisher fails, inspect
   Steam first: the local attempt marker blocks accidental repeat uploads.

Preparation updates and stages TAECore/version.hpp from the changelog.
The rebuild list checks source content, include rules, the public key and
both installed files against a local record of a verified build. Missing
records require a one-time rebuild. Do not stage the local build records.
The existing signed 615th_Radios and TAECompositions are carried over.
No attendance service, private server addons, keys other than the public
AshenEnclave.bikey, or other mod projects are packaged.

For local testing only, run the following in PowerShell with Arma closed:

    .\Workshop-Release.ps1 -Action BuildLocal -LocalAddons TAEObjects,TAEUnits

This builds, signs, installs and verifies only the named public addons. It
does not stage Git changes, change the version, prepare a release or publish.

To test the review workflow offline, run `.\tools\test-workshop-release.ps1`.
It uses a disposable local Git repository and stand-in addons.
