params [["_unit", objNull, [objNull]]];
if (!hasInterface || {isNull _unit}) exitWith {};

[_unit] spawn {
	params ["_unit"];
	private _deadline = diag_tickTime + 20;
	waitUntil {
		sleep 0.1;
		isNull _unit || {diag_tickTime >= _deadline} ||
		{_unit isEqualTo player && {local _unit} && {!isNil {_unit getVariable "TAE_joinWearablePreset"}}}
	};
	if (isNull _unit || {_unit isNotEqualTo player} || {!local _unit} || {!alive _unit} ||
		{missionNamespace getVariable ["TAE_joinWearableHandled", false]}) exitWith {};
	private _preset = _unit getVariable ["TAE_joinWearablePreset", []];
	if !(_preset isEqualTypeParams ["", "", ""]) exitWith {};
	missionNamespace setVariable ["TAE_joinWearableHandled", true];

	_preset params ["_uniform", "_vest", "_helmet"];
	if (_preset findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} >= 0) exitWith {};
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
