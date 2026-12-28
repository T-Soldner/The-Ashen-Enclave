if (!hasInterface) exitWith {};
private _mag = configFile >> "CfgMagazines" >> "knd_vehicles_drones_reconDrone_throwable";
if (getNumber (_mag >> "knd_vehicles_drones_isThrowable") != 0 ||
    {!isClass (configFile >> "CfgVehicles" >> getText (_mag >> "knd_vehicles_drones_throwableDroneType"))}) exitWith {
    diag_log "[TAE Recon] Unexpected KND magazine configuration; deployment handler not installed.";
};

// ACE fires the weapon event when priming. Only its release event starts the timer.
["ace_firedPlayer", {
    params ["_unit", "_weapon", "", "", "", "_magazine", "_projectile"];
    if (_weapon != "Throw" || {_magazine != "knd_vehicles_drones_reconDrone_throwable"}) exitWith {};
    if (_projectile isEqualTo (_unit getVariable ["ace_advanced_throwing_activeThrowable",objNull])) exitWith {};
    [_unit, _projectile] call TAEDrones_fnc_deployReconDrone;
}] call CBA_fnc_addEventHandler;

["ace_throwableThrown", {
    _this call TAEDrones_fnc_deployReconDrone;
}] call CBA_fnc_addEventHandler;
