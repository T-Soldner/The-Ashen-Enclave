if (!hasInterface || {isNil "WBK_WHF_CheckIfAnim"} || {!isNil "TAE_originalHwfCheckIfAnim"}) exitWith {};

// HWF's FiredBIS handler resolves this function on each shot. Its standing
// switchMove makes Centurios hand control away and stop flight.
TAE_originalHwfCheckIfAnim = WBK_WHF_CheckIfAnim;
WBK_WHF_CheckIfAnim = {
    params ["_unit", "_weapon"];
    if (
        (missionNamespace getVariable ["CJETPACK_active", false])
        && {_unit isEqualTo CJETPACK_unit}
        && {local _unit && {isPlayer _unit}}
        && {stance _unit == "STAND" && {!isWeaponDeployed _unit}}
        && {
            _weapon in WBK_HeavyWeaponsArray
            || {getText (configFile >> "CfgWeapons" >> _weapon >> "WBK_UseHeavyWeaponFramework") != ""}
        }
    ) exitWith {};

    _this call TAE_originalHwfCheckIfAnim
};
