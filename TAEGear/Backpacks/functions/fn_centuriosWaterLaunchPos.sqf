params ["_unit"];
if (!hasInterface || {isNull _unit} || {!local _unit} ||
	{_unit != (call CBA_fnc_currentUnit)} ||
	{!((backpackContainer _unit) isKindOf "tae_jetpack_centurios_base")}) exitWith {[]};

private _motion = (toLower animationState _unit) select [1, 3];
if !(_motion in ["bdv", "bsw", "dve", "sdv", "ssw", "swm"]) exitWith {[]};
private _pos = getPosASL _unit;
if !(surfaceIsWater _pos) exitWith {[]};

// Swimmers' feet sit below the surface. Measure depth at the eyes and allow
// a small dip under a wave, but never lift a diver from depth.
private _waterZ = (_pos select 2) - (getPosASLW _unit select 2);
if ((_waterZ - (eyePos _unit select 2)) > 0.5) exitWith {[]};
private _launchZ = (_waterZ max 0) + 0.25;
if ((_launchZ - (_pos select 2)) > 2.5 || {_launchZ < (_pos select 2)}) exitWith {[]};
_pos set [2, _launchZ];
_pos
