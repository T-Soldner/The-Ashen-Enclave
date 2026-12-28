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
    // Upgrade Fade's old Freelancer preset without changing an explicit alternate vest.
    if ((_preset param [2,""]) == "tae_fade_helmet" &&
        {toLower (_preset param [1,""]) in ["","tae_karr_armor_medium_ma"]}) then {
        _preset = +_preset;
        _preset set [1,"tae_fade_armor"];
    };
    _gear set [_x,_preset];
    _access set [_x,_y param [3,["fd",""]]];
} forEach _records;
TAE_personnelDefaults = _defaults;
TAE_specializationAssignments = _active;
TAE_specializationCertifications = _trained;
TAE_personnelWearables = _gear;
TAE_personnelAccess = _access;
