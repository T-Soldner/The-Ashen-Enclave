params ["_unit"];
private _assigned = _unit getVariable ["TAE_assignedSpecializations", []];
private _points = 0;
private _lines = ["Rifleman: default"];
{
	_x params ["_key", "_name", "_cost"];
	private _selected = _key in _assigned;
	if (_selected) then {_points = _points + _cost};
	_lines pushBack format ["%1: %2 points%3", _name, _cost, ["", " (assigned)"] select _selected];
} forEach (call TAE_fnc_specializationCatalog);
hintSilent parseText (format ["Specializations (%1/9 points)<br/><br/>", _points] + (_lines joinString "<br/>"));
