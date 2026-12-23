if (!isServer || {isRemoteExecuted}) exitWith {};
params ["_records"];
private _active = createHashMap;
private _trained = createHashMap;
private _gear = createHashMap;
private _access = createHashMap;
private _defaults = createHashMap;
{
    _y params ["_primary","_certs","_preset"];
    private _oldDefault = TAE_personnelDefaults getOrDefault [_x, []];
    private _selected = TAE_specializationAssignments getOrDefault [_x, _oldDefault];
    // Follow new defaults unless a player made a still-valid session choice.
    if (_selected isEqualTo _oldDefault || {(_selected - _certs) isNotEqualTo []}) then {
        _selected = _primary;
    };
    _active set [_x,_selected];
    _defaults set [_x,_primary];
    _trained set [_x,_certs];
    _gear set [_x,_preset];
    _access set [_x,_y param [3,["fd",""]]];
} forEach _records;
TAE_personnelDefaults = _defaults;
TAE_specializationAssignments = _active;
TAE_specializationCertifications = _trained;
TAE_personnelWearables = _gear;
TAE_personnelAccess = _access;
