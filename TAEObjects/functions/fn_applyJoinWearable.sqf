params [["_unit", objNull, [objNull]]];
if (!hasInterface || {isNull _unit} || {!(missionNamespace getVariable ["TAE_autoJoinWearables",true])} ||
    {missionNamespace getVariable ["TAE_joinWearableHandled",false]}) exitWith {};

[_unit] spawn {
	params ["_unit"];
	// Allow both exporter and server refresh cycles, even after an initial empty delivery.
	private _deadline = diag_tickTime + 90;
	private _confirmedFoundling = {
		private _access = _unit getVariable ["TAE_gearAccess",[]];
		(_access param [0,""]) == "fd" && {_access param [2,false,[true]]}
	};
	waitUntil {
		sleep 0.1;
		isNull _unit || {diag_tickTime >= _deadline} ||
		{missionNamespace getVariable ["TAE_joinWearableHandled",false]} ||
		{_unit isEqualTo player && {local _unit} && {
			call _confirmedFoundling || {(_unit getVariable ["TAE_joinWearablePreset",[]]) isEqualTypeParams ["","",""]}
		}}
	};
	if (isNull _unit || {_unit isNotEqualTo player} || {!local _unit} || {!alive _unit} ||
		{!(missionNamespace getVariable ["TAE_autoJoinWearables",true])} ||
		{missionNamespace getVariable ["TAE_joinWearableHandled", false]}) exitWith {};
	if (call _confirmedFoundling) exitWith {
		missionNamespace setVariable ["TAE_joinWearableHandled", true];
		[_unit] call TAE_fnc_applyFoundlingKit;
	};
	private _preset = _unit getVariable ["TAE_joinWearablePreset", []];
	if !(_preset isEqualTypeParams ["", "", ""]) exitWith {};
	_preset params ["_uniform", "_vest", "_helmet"];
	if (_preset findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} >= 0) exitWith {};
	missionNamespace setVariable ["TAE_joinWearableHandled", true];
	private _before = getUnitLoadout _unit;
	private _wanted = +_before;
	if (_uniform != "") then {_wanted set [3, [_uniform, (_before select 3) param [1, []]]]};
	if (_vest != "") then {_wanted set [4, [_vest, (_before select 4) param [1, []]]]};
	if (_helmet != "") then {_wanted set [6, _helmet]};
	if (_before isEqualTo _wanted) exitWith {};
	_unit setUnitLoadout [_wanted, false];
	if !(getUnitLoadout _unit isEqualTo _wanted) then {
		_unit setUnitLoadout [_before, false];
		systemChat "Automatic wearable skipped: the new gear could not preserve the starting loadout.";
	};
};
