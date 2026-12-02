params ["_unit"];

if (!local _unit || {!alive _unit} || {vehicle _unit != _unit} ||
	{!(missionNamespace getVariable ["CJETPACK_set_fuelOn", false])} ||
	{missionNamespace getVariable ["CJETPACK_active", false]} ||
	{missionNamespace getVariable ["CJETPACK_busy", false]} ||
	{!([_unit] call CJETPACK_fnc_hasJetpack)} ||
	{(magazines _unit) findIf {toLower _x == "knd_jetpacks_fuelcan"} < 0}) exitWith {0};

private _capacity = ([backpack _unit] call CJETPACK_fnProfile) get "tank";
private _missing = _capacity - ([_unit] call CJETPACK_fnc_fuelGet);
if (_missing < 0.005) exitWith {0};
(_capacity * 0.8) min _missing
