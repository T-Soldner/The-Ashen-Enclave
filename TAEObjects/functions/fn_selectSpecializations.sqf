params [["_unit", objNull, [objNull]], ["_gonk", objNull, [objNull]], ["_keys", [], [[]]]];
if (!isServer || {isNull _unit} || {!isPlayer _unit} || {!alive _unit}) exitWith {};
if (isMultiplayer && {!isRemoteExecuted || {remoteExecutedOwner != owner _unit}}) exitWith {};
if (!(_gonk isKindOf "TAE_Specialization_Service_Gonk_Droid") || {_unit distance _gonk > 5}) exitWith {};
private _uid = getPlayerUID _unit;
if (_uid isEqualTo "" || {isNil "TAE_specializationCertifications"}) exitWith {};
private _trained = TAE_specializationCertifications getOrDefault [_uid, []];
if (count _keys > count _trained || {!(_keys isEqualTypeAll "")} ||
	{count (_keys arrayIntersect _keys) != count _keys} || {(_keys - _trained) isNotEqualTo []}) exitWith {};
private _catalog = call TAE_fnc_specializationCatalog;
if ((_keys - (_catalog apply {_x select 0})) isNotEqualTo []) exitWith {};
private _points = 0;
{if ((_x select 0) in _keys) then {_points = _points + (_x select 2)}} forEach _catalog;
if (_points > 10) exitWith {};
private _previous = TAE_specializationAssignments getOrDefault [_uid, []];
if (count _previous == count _keys && {(_keys - _previous) isEqualTo []}) exitWith {};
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
if (backpack _unit != "") then {removeBackpackGlobal _unit};
TAE_specializationAssignments set [_uid, _keys];
_unit setVariable ["TAE_assignedSpecializations", _keys, true];
