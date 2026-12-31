# The Ashen Enclave Workshop releases

Run from PowerShell on `dev`. The destination is The Ashen Enclave, Steam
Workshop item 3690951630. The default action only previews.

1. Fetch origin and review the entire difference from main, including commits
   already on dev. Stage only intended mod changes. Commit unrelated changes
   separately. Close Arma before building.
2. Run `.\Workshop-Release.ps1` to see the pending notes and rebuild list.
   To start a new version when dev and main have the same changelog version,
   supply `-Bump Revision -Notes 'First player-facing change.','Second change.'`.
   Choose Major, Feature, Content or Revision per AGENTS.md. Only use player-facing bullets.
3. Run `.\Workshop-Release.ps1 -Action Prepare` with the same notes for a
   new version, or without notes for a pending version. To revise pending
   notes edit and stage CHANGELOG.md, then prepare again. If the pending version
   is already on main, this requires the matching local preparation receipt
   and no Workshop upload attempt. Run Release again after reviewing the changes
   and obtain fresh approval for the updated package. Preparation installs
   rebuilt PBOs and signatures locally and snapshots public files under
   `.codex_tmp\workshop`. Check the package and test in game.
4. When authorized to release to Git, run `.\Workshop-Release.ps1 -Action Release`.
   It commits staged mod changes, fast-forwards dev and main on origin together,
   and prints the approval code. It does not upload to Steam.
5. Review the exact notes and package. Only after explicit Workshop approval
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
