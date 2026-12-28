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
        _states pushBack [_driver, [], [], [], 0, 0, _vehicle, true, false, false, 0];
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
            _states pushBack [_unit, [], [], [], 0, 0, objNull, false, false, false, 0];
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

    // Keep simulation changes local to this module's population, not the mission's AI settings.
    // Four batches per two-second sweep, with independent phases for overlapping modules.
    private _batch = 1 max (ceil (count _states / 4));
    private _nextReport = 0;
    private _lastReport = [];
    // Mission authors can set TAE_populationManual on an NPC or vehicle to take it over.
    private _controlled = {
        params ["_actor"];
        !local _actor || {isPlayer _actor} || {!isNull (remoteControlled _actor)} ||
            {_actor getVariable ["TAE_populationManual",false]}
    };
    // Waypoint indices can be reused after a Zeus edit. Only remove our own MOVE.
    private _removePatrol = {
        params ["_waypoint"];
        if (_waypoint isEqualTo [] || {isNull (_waypoint # 0)}) exitWith {};
        private _patrol = (waypoints (_waypoint # 0)) select {waypointName _x == "TAE_CivilianPatrol"};
        {deleteWaypoint _x} forEachReversed _patrol;
    };
    private _stopPatrol = {
        params ["_unit","_agent","_destination"];
        if (_destination isEqualTo [] || {!alive _unit} || {!local _unit} ||
            {isPlayer _unit} || {!isNull (remoteControlled _unit)}) exitWith {};
        // Don't override an order already issued by the mission or a new leader.
        private _target = (expectedDestination _unit) param [0,[]];
        if (_target isEqualTo [] || {_target distance2D _destination > 2}) exitWith {};
        if (_agent) then {
            _unit setDestination [getPosATL _unit,"LEADER PLANNED",true];
        } else {
            if (local group _unit && {count units group _unit == 1}) then {doStop _unit};
        };
    };
    sleep random 2;
    while {!isNull _logic} do {
        private _sweepStart = time;
        private _observers = allPlayers select {!(_x isKindOf "HeadlessClient_F")};
        private _tiers = [0,0,0,0]; // full, reduced, dormant, externally controlled
        {
            if (_forEachIndex > 0 && {_forEachIndex mod _batch == 0}) then {sleep 0.5};
            if (isNull _logic) exitWith {};
            _x params ["_unit", "_route", "_waypoint", "_destination", "_depart", "_deadline", "_vehicle", "_driving", "_paused", "_sleeping", "_nextUpdate"];
            private _agent = _useAgents && {!_driving};
            private _external = !alive _unit || {[_unit] call _controlled} ||
                {!_agent && {!local group _unit || {count units group _unit > 1}}} ||
                {!_driving && {!isNull objectParent _unit}} ||
                {_driving && {!alive _vehicle || {!local _vehicle} || {driver _vehicle != _unit} ||
                    {count crew _vehicle > 1} || {_vehicle getVariable ["TAE_populationManual",false]}}};
            // Wake at 1 km, sleep beyond 1.1 km. Never freeze moving traffic or
            // take ownership of an entity already disabled by another system.
            private _range = if (_sleeping) then {1000} else {1100};
            private _position = if (_external) then {[]} else {getPosATL _unit};
            private _nearby = if (_external) then {[]} else {_observers inAreaArray [_position,_range,_range,0,false]};
            private _far = !_external && {_nearby isEqualTo []};
            if (_sleeping && {!_far}) then {
                if (_driving && {!isNull _vehicle}) then {_vehicle enableSimulationGlobal true};
                if (!isNull _unit) then {_unit enableSimulationGlobal true};
                _x set [9,false];
                _x set [10,0];
                if (!_external && {_destination isNotEqualTo []}) then {
                    _deadline = time + (120 max ((_unit distance2D _destination) * 3));
                    _x set [5,_deadline];
                };
            };
            if (_external) then {
                if (alive _unit) then {_tiers set [3,(_tiers # 3) + 1]};
                if (!_paused) then {
                    [_unit,_agent,_destination] call _stopPatrol;
                    [_waypoint] call _removePatrol;
                    _x set [1, []];
                    _x set [2, []];
                    _x set [8, true];
                };
                continue
            };
            if (_paused) then {
                // Remote control may have prevented stopping the old order on takeover.
                [_unit,_agent,_destination] call _stopPatrol;
                _x set [3, []];
                _x set [4, time + 2];
                _x set [8, false];
                _x set [10,0];
                continue
            };
            if (_far) then {
                if (!_sleeping && {simulationEnabled _unit} && {_driving || {isTouchingGround _unit}} &&
                    {!_driving || {simulationEnabled _vehicle && {(vectorMagnitude (velocity _vehicle)) < 0.3}}}) then {
                    _unit enableSimulationGlobal false;
                    if (_driving) then {_vehicle enableSimulationGlobal false};
                    _x set [9,true];
                    _sleeping = true;
                };
                if (_sleeping) then {
                    _tiers set [2,(_tiers # 2) + 1];
                    continue
                };
                // Let moving vehicles finish their current leg without issuing new orders.
                _tiers set [1,(_tiers # 1) + 1];
                continue
            };
            if ((_nearby inAreaArray [_position,500,500,0,false]) isEqualTo []) then {
                _tiers set [1,(_tiers # 1) + 1];
                if (time < _nextUpdate) then {continue};
                _x set [10,time + 8];
            } else {
                _tiers set [0,(_tiers # 0) + 1];
                _x set [10,0];
            };
            if (_driving) then {_vehicle limitSpeed 50;};
            if (_destination isNotEqualTo []) then {
                private _arrived = _unit distance2D _destination < (if (_driving) then {10} else {4});
                if (_arrived || {time > _deadline}) then {
                    [_waypoint] call _removePatrol;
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
                            _wp = (group _unit) addWaypoint [_point, 0, -1, "TAE_CivilianPatrol"];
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
        _logic setVariable ["TAE_populationTiers",_tiers];
        if (time >= _nextReport && {_tiers isNotEqualTo _lastReport}) then {
            diag_log format ["[TAE] Civilian tiers at %1: full/reduced/dormant/external=%2",_center,_tiers];
            _lastReport = _tiers;
            _nextReport = time + 60;
        };
        sleep (0.1 max (_sweepStart + 2 - time));
    };
    // Release our simulation locks even if Zeus deletes an area mid-sweep.
    {
        private _unit = _x # 0;
        private _vehicle = _x # 6;
        [_x # 2] call _removePatrol;
        if (_x # 9) then {
            if (!isNull _vehicle) then {_vehicle enableSimulationGlobal true};
            if (!isNull _unit) then {_unit enableSimulationGlobal true};
        };
        if (!isNull _unit && {[_unit] call _controlled}) then {continue};
        if (!isNull _unit && {!isNull group _unit} && {count units group _unit > 1}) then {continue};
        if (!isNull _vehicle && {!local _vehicle || {_vehicle getVariable ["TAE_populationManual",false]} ||
            {(crew _vehicle - [_unit]) isNotEqualTo []}}) then {continue};
        if (!isNull _unit) then {deleteVehicle _unit};
        if (!isNull _vehicle) then {deleteVehicle _vehicle};
    } forEach _states;
    {if (!isNull _x && {units _x isEqualTo []}) then {deleteGroup _x;};} forEach _groups;
};
