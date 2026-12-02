params ["_unit"];
if (([_unit] call TAE_fnc_centuriosFuelCanAmount) <= 0 ||
	{_unit getVariable ["TAE_centuriosCanRefueling", false]}) exitWith {false};

private _pack = backpackContainer _unit;
private _cleanup = {
	params ["_unit"];
	_unit setVariable ["TAE_centuriosCanRefueling", false];
	if (alive _unit && {vehicle _unit == _unit}) then {
		[_unit, "AmovPknlMstpSnonWnonDnon", 2] call ace_common_fnc_doAnimation;
	};
};
_unit setVariable ["TAE_centuriosCanRefueling", true];
[_unit, "Acts_carFixingWheel", 1] call ace_common_fnc_doAnimation;

[ace_common_fnc_progressBar, [
	5, [_unit, _pack, _cleanup],
	{
		params ["_args"];
		_args params ["_unit", "_pack", "_cleanup"];
		[_unit] call _cleanup;
		if (backpackContainer _unit != _pack) exitWith {};
		private _amount = [_unit] call TAE_fnc_centuriosFuelCanAmount;
		if (_amount <= 0) exitWith {};
		private _cans = (magazines _unit) select {toLower _x == "knd_jetpacks_fuelcan"};
		_unit removeMagazine (_cans select 0);
		if (({toLower _x == "knd_jetpacks_fuelcan"} count (magazines _unit)) != (count _cans) - 1) exitWith {};
		[_unit, ([_unit] call CJETPACK_fnc_fuelGet) + _amount] call CJETPACK_fnc_fuelSet;
		hintSilent "Jetpack refueled.";
	},
	{
		params ["_args"];
		_args params ["_unit", "", "_cleanup"];
		[_unit] call _cleanup;
	},
	"Refueling Centurios Jetpack...",
	{
		params ["_args"];
		_args params ["_unit", "_pack"];
		backpackContainer _unit == _pack && {([_unit] call TAE_fnc_centuriosFuelCanAmount) > 0}
	}
]] call CBA_fnc_execNextFrame;
true
