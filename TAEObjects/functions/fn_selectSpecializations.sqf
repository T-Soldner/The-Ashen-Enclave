#include "engineer_specs.hpp"
params [["_unit", objNull, [objNull]], ["_gonk", objNull, [objNull]], ["_keys", false], ["_id", -1, [0]]];
if (!isServer || {isNull _unit} || {!isPlayer _unit} || {!alive _unit}) exitWith {};
if (isMultiplayer && {!isRemoteExecuted || {remoteExecutedOwner != owner _unit}}) exitWith {};
private _reply = {
	params ["_ok","_message"];
	_unit setVariable ["TAE_specializationReply",[_id,_ok,_message],if (local _unit) then {false} else {owner _unit}];
};
if (!(_gonk isKindOf "TAE_Specialization_Service_Gonk_Droid") || {_unit distance _gonk > 5}) exitWith {
	[false,"Return to the specialization Gonk."] call _reply
};
private _uid = getPlayerUID _unit;
if (_uid isEqualTo "" || {isNil "TAE_specializationCertifications"}) exitWith {
	[false,"Waiting for server personnel data."] call _reply
};
private _trained = TAE_specializationCertifications getOrDefault [_uid, []];
// Only an explicitly supplied empty array requests Standard Equipment.
if (!(_keys isEqualType []) || {count _keys > count _trained} ||
	{_keys isNotEqualTo [] && {!(_keys isEqualTypeAll "")}} ||
	{count (_keys arrayIntersect _keys) != count _keys} || {(_keys - _trained) isNotEqualTo []}) exitWith {
	[false,"Invalid or uncertified selection. Reopen the Gonk."] call _reply
};
private _catalog = call TAE_fnc_specializationCatalog;
if ((_keys - (_catalog apply {_x select 0})) isNotEqualTo []) exitWith {[false,"Unknown specialization."] call _reply};
private _points = 0;
{if ((_x select 0) in _keys) then {_points = _points + (_x select 2)}} forEach _catalog;
if (_points > 10) exitWith {[false,"Selection exceeds 10 points."] call _reply};
private _previous = TAE_specializationAssignments getOrDefault [_uid, []];
if (count _previous == count _keys && {(_keys - _previous) isEqualTo []}) exitWith {
	[true,"Specializations unchanged."] call _reply
};
{
	if (!isNull _x) then {
		clearWeaponCargoGlobal _x;
		clearMagazineCargoGlobal _x;
		clearItemCargoGlobal _x;
		clearBackpackCargoGlobal _x;
	};
} forEach [uniformContainer _unit, vestContainer _unit, backpackContainer _unit];
private _primary = primaryWeapon _unit;
if (_primary != "") then {_unit removeWeaponGlobal _primary};
private _launcher = secondaryWeapon _unit;
if (_launcher != "") then {_unit removeWeaponGlobal _launcher};
if ((TAE_ENGINEER_SPECS arrayIntersect _keys) isEqualTo [] && {handgunWeapon _unit == "3AS_FusionCutter_F"}) then {
	_unit removeWeaponGlobal (handgunWeapon _unit);
};
if (backpack _unit != "") then {removeBackpackGlobal _unit};
TAE_specializationAssignments set [_uid, _keys];
_unit setVariable ["TAE_assignedSpecializations", _keys, true];
if ("suas" in _previous && {!("suas" in _keys)}) then {
	["TAE_removeDroidsmithTerminal", [_unit], _unit] call CBA_fnc_targetEvent;
};
[true,if (_keys isEqualTo []) then {"Standard Equipment applied."} else {format ["Specializations applied: %1/10 points.",_points]}] call _reply;
