params ["_class", "_pad", ["_clearHull", false]];
if (!isServer || {isNull _pad}) exitWith {objNull};
private _elevation = if (_class isKindOf "TAE_KomrkFighter_Transport") then {2} else {1};
private _position = (getPosASL _pad) vectorAdd [0,0,_elevation];
private _vehicle = createVehicle [_class, ASLToAGL _position, [], 0, "CAN_COLLIDE"];
if (isNull _vehicle) exitWith {objNull};
_vehicle enableSimulationGlobal false;
_vehicle setDir getDir _pad;
_vehicle setVectorUp [0,0,1];
if (_clearHull) then {
    private _bottom = ((0 boundingBoxReal _vehicle) # 0) # 2;
    private _surface = getPosASL _pad # 2;
    if !(_vehicle isKindOf "Air") then {
        _surface = _surface max (getTerrainHeightASL _position);
    };
    _position set [2, _surface + _elevation - _bottom];
    _vehicle setPosWorld _position;
} else {
    _vehicle setPosASL _position;
};
_vehicle setVelocity [0,0,0];
_vehicle enableSimulationGlobal true;
_vehicle
