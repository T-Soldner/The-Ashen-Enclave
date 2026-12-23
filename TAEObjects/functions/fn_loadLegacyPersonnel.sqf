if (!isServer || {isRemoteExecuted}) exitWith {};
private _config = configFile >> "CfgTAESpecializations";
private _catalog = call TAE_fnc_specializationCatalog;
private _known = _catalog apply {_x select 0};
private _records = createHashMap;
{
    if (_x isEqualTypeParams ["",[]]) then {
        _x params ["_uid","_keys"];
        _records set [_uid,[[],_keys arrayIntersect _known,[]]];
    };
} forEach getArray (_config >> "certifications");
{
    if (_x isEqualTypeParams ["",[]]) then {
        _x params ["_uid","_keys"];
        private _row = _records getOrDefault [_uid,[[],[],[]]];
        private _valid = _keys arrayIntersect _known;
        private _points = 0;
        {if ((_x select 0) in _valid) then {_points = _points + (_x select 2)}} forEach _catalog;
        // Original assignments-only exports predate the separate certifications array.
        if !(isArray (_config >> "certifications")) then {_row set [1,_valid]};
        if (_points <= 10 && {count _valid == count _keys} && {(_valid - (_row select 1)) isEqualTo []}) then {
            _row set [0,_valid];
        };
        _records set [_uid,_row];
    };
} forEach getArray (_config >> "assignments");
{
    if (_x isEqualTypeParams ["","","",""]) then {
        _x params ["_uid","_uniform","_vest","_helmet"];
        private _gear = [_uniform,_vest,_helmet];
        if (_gear findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} < 0) then {
            private _row = _records getOrDefault [_uid,[[],[],[]]];
            _row set [2,_gear];
            _records set [_uid,_row];
        };
    };
} forEach getArray (configFile >> "CfgTAEJoinWearables" >> "assignments");
[_records] call TAE_fnc_installPersonnel;
TAE_personnelStatus = if (isClass _config) then {""} else {"No personnel provider"};
