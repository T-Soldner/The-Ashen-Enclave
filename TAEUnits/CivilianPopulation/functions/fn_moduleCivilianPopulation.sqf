params ["_logic", "_synced", ["_activated", true]];
if (is3DEN || {!isServer} || {!_activated} || {isNull _logic}) exitWith {};
if (_logic getVariable ["TAE_populationStarted", false]) exitWith {};
_logic setVariable ["TAE_populationStarted", true];

[_logic] spawn {
    params ["_logic"];
    private _count = round ((_logic getVariable ["Count", 15]) max 5 min 40);
    private _vehicleCount = round ((_logic getVariable ["VehicleCount", 0]) max 0 min 10);
    private _useAgents = _logic getVariable ["UseAgents", false];
    private _vehiclePool = ["ls_vehicle_v35", "ls_vehicle_105kLancer_civ", "WM_74Z_Imperial_Brown",
        "JMSLLTE_C_veh_x34_F", "JMSLLTE_C_veh_g17_F", "JMSLLTE_C_veh_AA2_F",
        "JMSLLTE_C_veh_AA5_F", "JMSLLTE_C_veh_AA5sup_F"] select {
        isClass (configFile >> "CfgVehicles" >> _x)
    };
    private _waypointCount = round ((_logic getVariable ["Waypoints", 5]) max 1 min 20);
    private _pauseChance = (_logic getVariable ["PauseChance", 35]) max 0 min 100;
    private _center = getPosATL _logic;
    private _dimensions = _logic getVariable ["objectArea", [100,100,0,false,-1]];
    _dimensions params ["_a", "_b", "_angle", "_rectangle"];
    _a = _a max 5;
    _b = _b max 5;
    private _area = [_center, _a, _b, _angle, _rectangle];
    private _units = [];
    private _groups = [];
    private _states = [];
    private _vehicles = [];
    diag_log format ["[TAE] Civilian population: requested %1 pedestrians, %2 vehicles; available vehicle classes: %3.", _count, _vehicleCount, _vehiclePool];

    private _class = "TAE_Unit_Civilian_Random";
    // Bounded rejection sampling: never substitute an unsafe out-of-area point.
    private _sample = {
        params ["_nearIcon", ["_driving", false], ["_tries", 60], ["_model", ""]];
        private _result = [];
        for "_attempt" from 1 to _tries do {
            if (_result isNotEqualTo []) exitWith {};
            private _spawnRadius = if (_driving) then {15 + _vehicleCount * 3} else {15};
            private _sampleA = if (_nearIcon) then {_a min _spawnRadius} else {_a * 0.95};
            private _sampleB = if (_nearIcon) then {_b min _spawnRadius} else {_b * 0.95};
            private _x = (random 2 - 1) * _sampleA;
            private _y = (random 2 - 1) * _sampleB;
            if (!_rectangle) then {
                // Square root gives uniform area coverage, not a ring at the perimeter.
                private _radius = sqrt (random 1);
                private _bearing = random 360;
                _x = _sampleA * _radius * cos _bearing;
                _y = _sampleB * _radius * sin _bearing;
            };
            private _pos = [(_center # 0) + _x * cos _angle + _y * sin _angle,
                (_center # 1) - _x * sin _angle + _y * cos _angle, 0];
            if (_pos inArea _area && {!surfaceIsWater _pos}) then {
                // At spawn, let the engine search around obstructions using the actual model.
                // Patrol waypoints use cheaper point tests.
                private _safe = if (_model != "" && {(_attempt mod 4) == 0}) then {
                    _pos findEmptyPosition [0, 10, _model]
                } else {
                    _pos isFlatEmpty [if (_driving) then {2} else {0.5}, -1, 0.5, if (_driving) then {2} else {1}, 0, false]
                };
                if (_safe isNotEqualTo [] && {_safe inArea _area} && {!surfaceIsWater _safe} &&
                    {((surfaceNormal _safe) # 2) > 0.88} &&
                    {(_vehicles findIf {_x distance2D _safe < ((_x getVariable ["TAE_populationRadius", 2]) + 1)}) < 0} &&
                    {(_units findIf {_x distance2D _safe < (if (_driving) then {4} else {1.5})}) < 0} &&
                    {_model == "" || {_driving} || {(_safe nearEntities ["Man", 1.5]) isEqualTo []}}) exitWith {
                    _result = [_safe # 0, _safe # 1, 0];
                };
            };
        };
        _result
    };

    private _sampleSpawn = {
        private _pos = [true, false, 12, _class] call _sample;
        if (_pos isEqualTo []) then {
            _pos = [false, false, 108, _class] call _sample;
        };
        _pos
    };

    private _headroom = {288 - ({side _x == civilian} count allGroups)};
    private _before = call _headroom;
    private _failures = createHashMap;
    private _failed = {
        params ["_reason"];
        _failures set [_reason, 1 + (_failures getOrDefault [_reason, 0])];
    };
    private _roads = [];
    if (_vehicleCount > 0) then {
        {
            private _road = _x;
            private _point = getPosATL _road;
            if (_point inArea _area && {!surfaceIsWater _point}) then {
                private _links = roadsConnectedTo _road;
                if (_links isNotEqualTo []) then {
                    _point set [2, 0];
                    _roads pushBack [_point, _road getDir (_links # 0)];
                    {
                        private _end = getPosATL _x;
                        // Only sample each interior road segment once.
                        if ((_end # 0) > (_point # 0) || {(_end # 0) == (_point # 0) && {(_end # 1) > (_point # 1)}}) then {
                            private _mid = _point vectorAdd ((_end vectorDiff _point) vectorMultiply 0.5);
                            _mid set [2, 0];
                            if (_mid inArea _area && {isOnRoad _mid} && {!surfaceIsWater _mid}) then {
                                _roads pushBack [_mid, _road getDir _x];
                            };
                        };
                    } forEach _links;
                };
            };
        } forEach (_center nearRoads (sqrt (_a*_a + _b*_b)));
    };

    // All modules share the server's live vehicles, including overlapping areas.
    private _clear = {
        params ["_pos", "_radius", ["_ignore", objNull]];
        if (!(_pos inArea _area) || {surfaceIsWater _pos}) exitWith {false};
        if (([0,90,180,270] findIf {!((_pos getPos [_radius, _x]) inArea _area)}) >= 0) exitWith {false};
        if ((_pos isFlatEmpty [_radius, -1, 0.35, _radius min 2, 0, false, _ignore]) isEqualTo []) exitWith {false};
        ((_pos nearEntities [["LandVehicle","Air","Ship","Man"], _radius + 15]) findIf {
            _x != _ignore && {_x distance2D _pos < _radius + (_x getVariable ["TAE_populationRadius", 2]) + 1}
        }) < 0
    };
    private _vehicleSite = {
        params ["_radius", "_type"];
        private _site = [];
        private _start = floor random (count _roads);
        for "_j" from 0 to ((count _roads min 48) - 1) do {
            private _candidate = _roads # ((_start + _j) mod count _roads);
            if ([_candidate # 0, _radius] call _clear) exitWith {_site = _candidate};
        };
        if (_site isNotEqualTo []) exitWith {_site};
        for "_j" from 1 to 32 do {
            private _pos = [false, true, 4, _type] call _sample;
            if (_pos isNotEqualTo [] && {[_pos, _radius] call _clear}) exitWith {_site = [_pos, _angle]};
        };
        _site
    };

    private _spawnVehicle = {
        params ["_type"];
        private _radius = ((sizeOf _type) * 0.45) max 2;
        private _site = [_radius, _type] call _vehicleSite;
        if (_site isEqualTo []) exitWith {["vehiclePlacement"] call _failed; false};
        _site params ["_pos","_dir"];
        private _vehicle = createVehicle [_type, _pos, [], 0, "NONE"];
        if (isNull _vehicle) exitWith {["vehicleCreation"] call _failed; false};
        _vehicle setDir _dir;
        (boundingBoxReal _vehicle) params ["_low", "_high"];
        private _corners = [
            [_low # 0, _low # 1, 0], [_low # 0, _high # 1, 0],
            [_high # 0, _low # 1, 0], [_high # 0, _high # 1, 0]
        ];
        private _outside = _corners findIf {
            private _corner = _vehicle modelToWorld _x;
            !(_corner inArea _area) || {surfaceIsWater _corner}
        };
        _vehicle setVariable ["TAE_populationRadius", _radius];
        // NONE may move the vehicle. Recheck the actual site before seating anyone.
        if (!alive _vehicle || {_outside >= 0} || {!([getPosATL _vehicle, _radius, _vehicle] call _clear)}) exitWith {
            deleteVehicle _vehicle;
            ["vehicleRelocatedOrBlocked"] call _failed;
            false
        };
        _vehicle setVehicleAmmo 0;
        {_vehicle removeMagazinesTurret [_x # 0, _x # 1]} forEach (magazinesAllTurrets _vehicle);
        clearMagazineCargoGlobal _vehicle;
        clearWeaponCargoGlobal _vehicle;
        private _group = createGroup [civilian, true];
        if (isNull _group) exitWith {
            deleteVehicle _vehicle;
            ["driverGroup"] call _failed;
            false
        };
        private _driver = _group createUnit [_class, getPosATL _vehicle, [], 0, "NONE"];
        if (!isNull _driver && {alive _driver}) then {
            _driver assignAsDriver _vehicle;
            _driver moveInDriver _vehicle;
        };
        if (isNull _driver || {!alive _driver} || {driver _vehicle != _driver}) exitWith {
            [if (isNull _driver || {!alive _driver}) then {"driverCreation"} else {"seating"}] call _failed;
            deleteVehicle _driver;
            deleteVehicle _vehicle;
            deleteGroup _group;
            false
        };
        _vehicle limitSpeed 50;
        _group setBehaviourStrong "SAFE";
        _group setCombatMode "BLUE";
        _group setSpeedMode "LIMITED";
        _units pushBack _driver;
        _groups pushBack _group;
        _vehicles pushBack _vehicle;
        _states pushBack [_driver, [], [], [], 0, 0, _vehicle, true, false];
        true
    };
    if !(isClass (configFile >> "CfgVehicles" >> _class)) exitWith {
        diag_log format ["[TAE] Civilian population at %1: missing unit class %2", _center, _class];
    };
    for "_i" from 1 to _vehicleCount do {
        if (isNull _logic) exitWith {};
        if (_vehiclePool isEqualTo []) exitWith {["noVehicleClasses"] call _failed};
        private _choices = +_vehiclePool;
        for "_try" from 1 to (count _choices) do {
            if ([_choices deleteAt (floor random count _choices)] call _spawnVehicle) exitWith {};
        };
    };
    private _footCount = 0;
    for "_i" from 1 to _count do {
        if (isNull _logic) exitWith {};
        private _pos = call _sampleSpawn;
        if (_pos isEqualTo []) then {["footPlacement"] call _failed} else {
            private _group = grpNull;
            private _unit = objNull;
            if (_useAgents) then {
                _unit = createAgent ["TAE_Unit_Civilian_Random", _pos, [], 0, "NONE"];
                if (!alive _unit) then {deleteVehicle _unit; ["agentCreation"] call _failed; continue};
                [_unit] call TAE_fnc_randomizeCivilian;
                _unit setBehaviour "SAFE";
            } else {
                _group = createGroup [civilian, true];
                if (isNull _group) then {["footGroup"] call _failed; continue};
                _unit = _group createUnit ["TAE_Unit_Civilian_Random", _pos, [], 0, "NONE"];
                if (!alive _unit) then {deleteVehicle _unit; deleteGroup _group; ["unitCreation"] call _failed; continue};
                _group setBehaviourStrong "SAFE";
                _group setSpeedMode "LIMITED";
                _group setCombatMode "BLUE";
            };
            if (!(_unit inArea _area) || {surfaceIsWater (getPosATL _unit)}) then {
                deleteVehicle _unit;
                if (!isNull _group) then {deleteGroup _group};
                ["footRelocated"] call _failed;
                continue
            };
            if (!isNull _group) then {_groups pushBack _group};
            _unit forceWalk true;
            _units pushBack _unit;
            // Unit, route, active waypoint, destination, departure time, deadline.
            _states pushBack [_unit, [], [], [], 0, 0, objNull, false, false];
            _footCount = _footCount + 1;
        };
    };
    private _liveDrivers = {alive _x && {alive driver _x}} count _vehicles;
    diag_log format [
        "[TAE] Civilian population at %1: pedestrians %2/%3 (agents=%4), vehicles %5/%6; live units=%7 seated vehicles=%8; civilian group headroom before/after=%9; failed attempts=%10; missing vehicle classes=%11",
        _center, _footCount, _count, _useAgents, count _vehicles, _vehicleCount,
        {alive _x} count _units, _liveDrivers, [_before, call _headroom], _failures, 8 - count _vehiclePool
    ];
    _logic setVariable ["TAE_populationUnits", _units];
    _logic setVariable ["TAE_populationVehicles", _vehicles];

    while {!isNull _logic} do {
        {
            _x params ["_unit", "_route", "_waypoint", "_destination", "_depart", "_deadline", "_vehicle", "_driving", "_paused"];
            private _agent = _useAgents && {!_driving};
            if (!alive _unit) then {continue};
            if (!local _unit || {isPlayer _unit} || {!isNull (remoteControlled _unit)} ||
                {!_agent && {!local group _unit}} ||
                {_driving && {!alive _vehicle || {!local _vehicle} || {driver _vehicle != _unit}}}) then {
                _x set [8, true];
                continue
            };
            if (_paused) then {
                if (_waypoint isNotEqualTo [] && {_waypoint in waypoints group _unit}) then {deleteWaypoint _waypoint};
                _x set [1, []];
                _x set [2, []];
                _x set [3, []];
                _x set [4, time + 2];
                _x set [8, false];
                continue
            };
            if (_driving) then {_vehicle limitSpeed 50;};
            if (_destination isNotEqualTo []) then {
                private _arrived = _unit distance2D _destination < (if (_driving) then {10} else {4});
                if (_arrived || {time > _deadline}) then {
                    if (_waypoint isNotEqualTo []) then {deleteWaypoint _waypoint;};
                    _x set [2, []];
                    _x set [3, []];
                    private _pause = if (_arrived && {random 100 < _pauseChance}) then {15 + random 105} else {0};
                    _x set [4, time + _pause];
                    if (_agent) then {
                        _unit setDestination [getPosATL _unit, "LEADER PLANNED", true];
                    } else {if (_arrived) then {doStop _unit;};};
                };
            } else {
                if (time >= _depart) then {
                    if (_route isEqualTo []) then {
                        for "_n" from 1 to _waypointCount do {
                            private _point = if (_driving && {_roads isNotEqualTo []}) then {
                                (selectRandom _roads) # 0
                            } else {[false, _driving] call _sample};
                            if (_point isNotEqualTo []) then {_route pushBack _point;};
                        };
                        _x set [1, _route];
                    };
                    if (_route isNotEqualTo []) then {
                        private _point = _route deleteAt 0;
                        private _wp = [];
                        if (_agent) then {
                            _unit setDestination [_point, "LEADER PLANNED", true];
                        } else {
                            _wp = (group _unit) addWaypoint [_point, 0];
                            _wp setWaypointType "MOVE";
                            _wp setWaypointSpeed "LIMITED";
                            _wp setWaypointCompletionRadius (if (_driving) then {8} else {3});
                            (group _unit) setCurrentWaypoint _wp;
                            _unit doMove _point;
                        };
                        _x set [2, _wp];
                        _x set [3, _point];
                        _x set [5, time + (120 max ((_unit distance2D _point) * 3))];
                    } else {_x set [4, time + 15];};
                };
            };
        } forEach _states;
        sleep 2;
    };
    // No automatic replacement of casualties. Deleting the module cleans its units.
    if (isNull _logic) then {{deleteVehicle _x;} forEach _units;};
    {deleteVehicle _x;} forEach _vehicles;
    {if (!isNull _x && {units _x isEqualTo []}) then {deleteGroup _x;};} forEach _groups;
};
