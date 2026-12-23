if (!hasInterface || {isNil "bocr_main_fnc_chestpack"}) exitWith {};

// Centurios runs this hook for both initial ignition and freefall restarts.
["canStart", {
	params ["_unit"];
	if (([_unit] call bocr_main_fnc_chestpack) != "") exitWith {
		"Weight exceeds takeoff capacity."
	};
	true
}, "TAEGear"] call CJETPACK_fnc_addHook;
