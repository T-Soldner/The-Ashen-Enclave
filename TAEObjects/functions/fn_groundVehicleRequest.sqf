params [["_terminal", objNull, [objNull]], ["_actor", objNull, [objNull]], ["_class", "", [""]]];
if (!isServer || {isNull _terminal} || {isNull _actor}) exitWith {};
if !(_terminal isKindOf "TAE_GroundTerminal") exitWith {};
if (!isPlayer _actor || {!alive _actor} || {vehicle _actor != _actor} || {_actor distance _terminal > 5}) exitWith {};
private _notify = {params ["_message"]; ["TAE_groundNotice", [_message], _actor] call CBA_fnc_targetEvent;};
private _data = _terminal getVariable ["TAE_groundData", []];
if (_data isEqualTo []) exitWith {};
_data params ["_pad", "_radius"];
if (isNull _pad) exitWith {};
if (_pad getVariable ["TAE_aircraftBusy", false]) exitWith {["Spawn area is busy."] call _notify;};
if (_class == "service") exitWith {
    [_terminal, _pad, _actor, _radius, "service", []] call TAE_fnc_serviceAircraftOnPad;
};
if (_class == "store") exitWith {
    [_terminal, _pad, _actor, _radius, "store", []] call TAE_fnc_aircraftStorageRequest;
};
if !(_class in (call TAE_fnc_getGroundVehicleClasses)) exitWith {["Vehicle is not authorized."] call _notify;};
private _distance = (_terminal getVariable ["TAE_groundDistance", 20]) max (_radius + 6);
if !([_terminal, _pad, _distance, _terminal getVariable ["TAE_groundFacing", 0]] call TAE_fnc_positionTerminalSpawnPad) exitWith {
    ["No supporting deck or ground near terminal height at the spawn point. Check terminal placement and spawn distance."] call _notify;
};
private _near = nearestObjects [_pad, ["Air", "LandVehicle", "Ship", "CAManBase"], _radius, true];
_near = _near select {abs ((getPosASL _x # 2) - (getPosASL _pad # 2)) < 15};
if (_near isNotEqualTo []) exitWith {["Clear people, vehicles and wrecks from the spawn area first."] call _notify;};
_pad setVariable ["TAE_aircraftBusy", true, true];
private _clearHull = _class == "TAE_PX10_R3" || {(toLower _class) find "tae_pkv5_" == 0};
private _vehicle = [_class, _pad, _clearHull] call TAE_fnc_spawnTerminalVehicle;
if (!isNull _vehicle) then {
    ["Vehicle ready. Move it clear before requesting another."] call _notify;
} else {["Vehicle creation failed."] call _notify;};
_pad setVariable ["TAE_aircraftBusy", false, true];
