// Only the dedicated host reads the private file. Never compile external data.
if (!isServer || {isRemoteExecuted}) exitWith {};
// Only two snapshots may remain. Checkpoint files contain no personnel data.
private _last = missionNamespace getVariable ["TAE_personnelGeneration",-1];
private _block = 64 * floor ((_last max 0) / 64);
while {fileExists (format ["\userconfig\TAE\tae-block-%1.txt",_block + 64])} do {
    _block = _block + 64;
};
private _generation = _last max 0;
for "_i" from (_block + 63) to (_block max (_generation + 1)) step -1 do {
    if (fileExists (format ["\userconfig\TAE\personnel-%1.txt",_i])) exitWith {_generation = _i};
};
if (_generation == _last) exitWith {};
private _path = if (_generation == 0) then {"\userconfig\TAE\personnel.txt"} else {
    format ["\userconfig\TAE\personnel-%1.txt",_generation]
};
private _raw = loadFile _path;
private _reject = {
    TAE_personnelStatus = if (isNil "TAE_personnelLoaded") then {"Personnel unavailable"} else {"Last valid roster (refresh failed)"};
    diag_log format ["[TAEPersonnel] Missing or invalid %1. Check exporter, -filePatching and allowedLoadFileExtensions.",_path];
};
if (_raw == "") exitWith {call _reject};
private _data = parseSimpleArray _raw;
if (isNil "_data" || {!(_data isEqualTypeParams ["",0,[],""])} || {count _data != 4}) exitWith {call _reject};
_data params ["_schema","_count","_rows","_end"];
if (_schema != "TAE1" || {_end != "END"} || {_count != count _rows}) exitWith {call _reject};

private _catalog = call TAE_fnc_specializationCatalog;
private _known = _catalog apply {_x select 0};
private _records = createHashMap;
private _invalid = _rows findIf {
    if (!(_x isEqualTypeParams ["",[],[],[]]) || {!(count _x in [4,5])}) exitWith {true};
    _x params ["_uid","_primary","_trained","_gear"];
    private _access = _x param [4,["fd",""],[[]]];
    if !(_access isEqualTypeParams ["",""] && {(_access select 0) in ["fd","mr","ma","mm","mv"]}) then {
        _access = ["fd",""];
    };
    if (count _uid != 17 || {_uid in _records} || {(toArray _uid) findIf {_x < 48 || _x > 57} >= 0}) exitWith {true};
    if ((_trained - _known) isNotEqualTo [] || {(_primary - _trained) isNotEqualTo []} ||
        {count (_primary arrayIntersect _primary) != count _primary}) exitWith {true};
    private _cost = 0;
    {if ((_x select 0) in _primary) then {_cost = _cost + (_x select 2)}} forEach _catalog;
    if (_cost > 10 || {_gear isNotEqualTo [] && {count _gear != 3 || {!(_gear isEqualTypeParams ["","",""])}}}) exitWith {true};
    if (_gear findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} >= 0) then {
        diag_log "[TAEPersonnel] Skipped one wearable with an unknown class.";
        _gear = [];
    };
    _records set [_uid, [_primary,_trained,_gear,_access]];
    false
};
if (_invalid >= 0) exitWith {call _reject};
[_records] call TAE_fnc_installPersonnel;
TAE_personnelLoaded = true;
TAE_personnelStatus = "";
TAE_personnelGeneration = _generation;
diag_log format ["[TAEPersonnel] Loaded %1 active personnel records. Generation %2.",_count,_generation];
