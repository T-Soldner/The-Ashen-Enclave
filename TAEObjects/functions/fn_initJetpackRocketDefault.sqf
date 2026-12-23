if (!hasInterface) exitWith {};

[{
    if (isNull player || {!local player}) exitWith {};
    private _pack = backpackContainer player;
    if (isNull _pack) exitWith {};
    if ((["tae_jetpack_Z4", "tae_jetpack_Z6", "tae_jetpack_Z12"] findIf {_pack isKindOf _x}) < 0) exitWith {};
    if !(isNil {_pack getVariable "knd_jetpack_ammotype"} &&
        {isNil {_pack getVariable "knd_jetpack_ammoitem"}} &&
        {_pack getVariable ["knd_jetpack_loaded", true]}) exitWith {};
    private _ammo = getText (configFile >> "CfgWeapons" >> "TAE_knd_z6rocket_AT" >> "knd_JetpackAmmoType");
    if (_ammo isEqualTo "" || {!isClass (configFile >> "CfgAmmo" >> _ammo)}) exitWith {};
    _pack setVariable ["knd_jetpack_ammotype", _ammo, true];
    _pack setVariable ["knd_jetpack_ammoitem", "TAE_knd_z6rocket_AT", true];
}, 0.25] call CBA_fnc_addPerFrameHandler;
