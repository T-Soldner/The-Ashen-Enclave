if (!hasInterface) exitWith {};

// The local started event runs after fuel and hook vetoes, before Centurios
// applies its queued flight animation. Break surface contact just once.
["CJETPACK_started", {
	params ["_unit"];
	if (!CJETPACK_active || {_unit != CJETPACK_unit}) exitWith {};
	private _launch = [_unit] call TAE_fnc_centuriosWaterLaunchPos;
	if (_launch isEqualTo []) exitWith {};
	_unit setPosASL _launch;
	_unit setVelocity [0, 0, 4];
	CJETPACK_holdZ = (_launch select 2) + 1.3;
}] call CBA_fnc_addEventHandler;
