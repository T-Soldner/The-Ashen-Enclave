if (_this call TAE_fnc_centuriosNativeCanStart) exitWith {true};
params [["_unit", objNull, [objNull]]];
private _launch = [_unit] call TAE_fnc_centuriosWaterLaunchPos;
if (_launch isEqualTo []) exitWith {false};

// Mirror the non-swimming gates in Centurios 5.80. A water exit is solo:
// moving a carried or escorted unit across the surface is unsafe.
if (([_unit] call CJETPACK_fnIsDown) ||
	{!isNull objectParent _unit} || {!isNull attachedTo _unit} ||
	{(_unit getVariable ["CJETPACK_locked", false]) isNotEqualTo false} ||
	{!([_unit] call CJETPACK_fnc_hasJetpack)} ||
	{(([backpack _unit] call CJETPACK_fnProfile) get "err") != ""} ||
	{CJETPACK_carryHand} || {!isNull CJETPACK_carry} || {!isNull CJETPACK_captive}) exitWith {false};
if ((["ace_captives_isHandcuffed", "ace_captives_isSurrendering",
	"ace_captives_isEscorting", "ace_dragging_isDragging", "ace_dragging_isCarrying"]
	findIf {_unit getVariable [_x, false]}) >= 0) exitWith {false};

// Check the whole ascent, including the pack and shoulders, under docks and boats.
private _from = getPosASL _unit;
private _top = _launch vectorAdd [0, 0, 2.2 + (CJETPACK_set_minHover max 1.3)];
private _blocked = [[0,0,0], [0.4,0,0], [-0.4,0,0], [0,0.4,0], [0,-0.4,0]] findIf {
	(lineIntersectsSurfaces [_from vectorAdd _x, _top vectorAdd _x, _unit, objNull, true, 1, "GEOM", "NONE"]) isNotEqualTo []
};
if (_blocked >= 0 && {!isNil "_cjetpackVeto"}) then {
	_cjetpackVeto = "Move to open water before launching.";
};
_blocked < 0
