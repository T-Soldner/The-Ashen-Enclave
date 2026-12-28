params ["_unit", "_projectile"];
if (isNull _projectile || {!local _unit} || {typeOf _projectile != "knd_vehicles_drones_reconDrone_ammo"}) exitWith {};
if (_projectile getVariable ["TAE_reconPending", false]) exitWith {};
_projectile setVariable ["TAE_reconPending", true];

[{
    params ["_unit", "_projectile"];
    if (isNull _projectile) exitWith {};
    private _origin = getPosASL _projectile;
    deleteVehicle _projectile;
    if (!alive _unit || {!local _unit}) exitWith {};

    private _magazine = "knd_vehicles_drones_reconDrone_throwable";
    private _type = getText (configFile >> "CfgMagazines" >> _magazine >> "knd_vehicles_drones_throwableDroneType");
    private _cancel = {
        params ["_reason"];
        diag_log format ["[TAE Recon] Deployment cancelled: %1 at %2", _reason, _origin];
        if (_unit canAdd _magazine) then {
            _unit addMagazine _magazine;
            systemChat "Probe droid returned. Throw it into a clear space away from people.";
        } else {
            systemChat "Probe droid deployment cancelled. No inventory space to return it.";
        };
    };

    // Check the launch volume before creating a vehicle, including overhead cover.
    private _launch = _origin vectorAdd [0,0,1.5];
    private _pos = ASLToAGL _launch;
    if (_unit distance _pos < 5 || {(_pos nearEntities [["CAManBase","LandVehicle","Air","Ship"],5]) isNotEqualTo []}) exitWith {
        ["too close to people or vehicles"] call _cancel;
    };
    if (lineIntersects [_origin, _launch, _projectile] || {terrainIntersectASL [_origin, _launch]} ||
        {([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1]] findIf {
            private _end = _launch vectorAdd _x;
            lineIntersects [_launch, _end, _projectile] || {terrainIntersectASL [_launch, _end]}
        }) >= 0}) exitWith {["blocked"] call _cancel};

    private _group = createGroup [side group _unit, true];
    if (isNull _group) exitWith {["no crew group"] call _cancel};
    private _drone = createVehicle [_type, _pos, [], 0, "CAN_COLLIDE"];
    if (isNull _drone) exitWith {deleteGroup _group; ["creation failed"] call _cancel};
    _drone setPosASL _launch;
    _drone setDir ((_unit getDir _drone) mod 360);
    _drone setVelocity [0,0,0];
    _group createVehicleCrew _drone;
    if (isNull driver _drone) exitWith {
        {deleteVehicle _x} forEach crew _drone;
        deleteVehicle _drone;
        deleteGroup _group;
        ["no pilot"] call _cancel;
    };
    _drone engineOn true;
    _unit connectTerminalToUAV _drone;
    {_x triggerDynamicSimulation false} forEach units _group;
    _group setGroupIdGlobal [[_unit] call ace_common_fnc_getName];
    diag_log format ["[TAE Recon] Deployed at %1, thrower distance %2 m", _launch, _unit distance _drone];
}, [_unit, _projectile], 1.5] call CBA_fnc_waitAndExecute;
