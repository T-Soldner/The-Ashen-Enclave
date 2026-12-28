params ["_unit"];
if (!hasInterface || {_unit != player} || {!alive _unit} || {!isNull objectParent _unit} ||
	{!isNil "ace_arsenal_camera"}) exitWith {};

private _items = [_unit getVariable ["TAE_assignedSpecializations", []]]
	call TAE_fnc_getSpecializationArsenalItems;
if (isNil "_items" || {!(_items isEqualType [])} || {_items isEqualTo []}) exitWith {
	diag_log "[TAE Arsenal] Specialization filter returned no items.";
	hintSilent "Specialization arsenal unavailable.";
};

// Each client uses its own virtual container; the placed crate is never mutated.
private _localBox = missionNamespace getVariable ["TAE_localSpecializationArsenal", objNull];
if (isNull _localBox) then {
	_localBox = "GroundWeaponHolder_Scripted" createVehicleLocal [0, 0, 0];
	_localBox hideObject true;
	missionNamespace setVariable ["TAE_localSpecializationArsenal", _localBox];
};
[_localBox, true, false] call ace_arsenal_fnc_removeVirtualItems;
[_localBox, _items, false] call ace_arsenal_fnc_addVirtualItems;
_unit setVariable ["TAE_manualWearables",true];
[_localBox, _unit, false] call ace_arsenal_fnc_openBox;
