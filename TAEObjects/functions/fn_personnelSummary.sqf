params ["_unit"];
if (!hasInterface || {_unit != player}) exitWith {};
private _active = _unit getVariable ["TAE_assignedSpecializations",[]];
private _trained = _unit getVariable ["TAE_trainedSpecializations",[]];
private _available = [];
private _selected = ["Standard Equipment"];
private _left = 10;
{
    _x params ["_key","_name","_cost"];
    if (_key in _trained) then {_available pushBack _name};
    if (_key in _active) then {
        _selected pushBack _name;
        _left = _left - _cost;
    };
} forEach (call TAE_fnc_specializationCatalog);
if (_available isEqualTo []) then {_available = ["None"]};
hintSilent format ["%1\n\nActive: %2\n\nTrained: %3\n\n%4 of 10 points remaining",
    _unit getVariable ["TAE_personnelStatus","Waiting for server data"],
    _selected joinString ", ",_available joinString ", ",_left];
