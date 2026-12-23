// Only the dedicated host reads the private file. Never compile external data.
if (!isServer || {isRemoteExecuted}) exitWith {};
private _raw = loadFile "\userconfig\TAE\personnel.txt";
if (_raw isEqualTo (missionNamespace getVariable ["TAE_lastPersonnelText", false])) exitWith {};
TAE_lastPersonnelText = _raw;
private _reject = {
    TAE_personnelStatus = if (isNil "TAE_personnelLoaded") then {"Personnel unavailable"} else {"Last valid roster (refresh failed)"};
    diag_log "[TAEPersonnel] Missing or invalid userconfig\TAE\personnel.txt. Check exporter, -filePatching and allowedLoadFileExtensions.";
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
    if (count _uid != 17 || {_uid in _records} || {(toArray _uid) findIf {_x < 48 || _x > 57} >= 0}) exitWith {true};
    if ((_trained - _known) isNotEqualTo [] || {(_primary - _trained) isNotEqualTo []} ||
        {count (_primary arrayIntersect _primary) != count _primary}) exitWith {true};
    private _cost = 0;
    {if ((_x select 0) in _primary) then {_cost = _cost + (_x select 2)}} forEach _catalog;
    if (_cost > 9 || {_gear isNotEqualTo [] && {count _gear != 3 || {!(_gear isEqualTypeParams ["","",""])}}}) exitWith {true};
    if (_gear findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} >= 0) then {
        diag_log "[TAEPersonnel] Skipped one wearable with an unknown class.";
        _gear = [];
    };
    _records set [_uid, [_primary,_trained,_gear]];
    false
};
if (_invalid >= 0) exitWith {call _reject};
[_records] call TAE_fnc_installPersonnel;
TAE_personnelLoaded = true;
TAE_personnelStatus = "";
diag_log format ["[TAEPersonnel] Loaded %1 active personnel records.",_count];
