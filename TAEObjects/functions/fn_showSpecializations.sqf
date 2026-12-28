params ["_unit", "_gonk"];
private _parent = findDisplay 46;
if (isNull _parent || {_unit != player}) exitWith {};
if (isNil {_unit getVariable "TAE_trainedSpecializations"}) exitWith {hintSilent "Waiting for server personnel data."};
private _trained = _unit getVariable ["TAE_trainedSpecializations", []];
private _active = _unit getVariable ["TAE_assignedSpecializations", []];
private _display = _parent createDisplay "RscDisplayEmpty";
_display setVariable ["TAE_specializationContext", [_unit, _gonk]];
private _w = safeZoneW min (safeZoneH * 0.72);
private _h = safeZoneH * 0.62;
private _x0 = 0.5 - _w / 2;
private _y0 = 0.5 - _h / 2;
private _create = {
	params ["_type", "_x", "_y", "_width", "_height", ["_text", ""]];
	private _ctrl = _display ctrlCreate [_type, -1];
	_ctrl ctrlSetPosition [_x0 + _w * _x, _y0 + _h * _y, _w * _width, _h * _height];
	if (_type != "RscCheckBox") then {_ctrl ctrlSetText _text};
	_ctrl ctrlCommit 0;
	_ctrl
};
private _back = ["RscText", 0, 0, 1, 1] call _create;
_back ctrlSetBackgroundColor [0.06, 0.07, 0.08, 0.98];
["RscText", 0.04, 0.025, 0.64, 0.10, "Specializations"] call _create;
private _counter = ["RscText", 0.70, 0.025, 0.27, 0.10] call _create;
private _status = _unit getVariable ["TAE_personnelStatus", "Personnel record loaded"];
["RscText", 0.04, 0.13, 0.92, 0.07, "Standard Equipment (default) | " + _status] call _create;
private _rows = [];
private _catalog = call TAE_fnc_specializationCatalog;
private _perColumn = 7 max (ceil ((count _catalog) / 2));
private _step = 0.616 / _perColumn;
{
	_x params ["_key", "_name", "_cost"];
	private _col = 0.04 + 0.48 * floor (_forEachIndex / _perColumn);
	private _row = 0.23 + _step * (_forEachIndex mod _perColumn);
	private _check = ["RscCheckBox", _col, _row, 0.042, 0.062] call _create;
	private _label = ["RscText", _col + 0.049, _row, 0.415, 0.062, format ["%1 (%2)", _name, _cost]] call _create;
	private _available = _key in _trained;
	_check cbSetChecked (_available && {_key in _active});
	_check ctrlEnable _available;
	if (_key == "tech") then {
		_label ctrlSetTooltip "Buckler Shield, Sonar Device (20 m), guided and unguided wrist rockets, lethal Super Darts and pain-relief Stim Darts.";
	};
	if (!_available) then {
		_check ctrlSetTooltip "Not certified";
		_label ctrlSetTextColor [0.55, 0.57, 0.60, 1];
		_label ctrlSetTooltip "Not certified";
	};
	_rows pushBack [_check, _key, _cost];
} forEach _catalog;
private _cancel = ["RscButton", 0.53, 0.89, 0.20, 0.075, "Cancel"] call _create;
private _apply = ["RscButton", 0.76, 0.89, 0.20, 0.075, "Apply"] call _create;
_apply ctrlSetTooltip "Changing specializations removes your primary weapon, launcher and backpack and empties your uniform and vest. Dropping Droidsmith also removes your UAV terminal.";
_display setVariable ["TAE_specializationControls", [_rows, _counter, _apply]];
private _refresh = {
	params ["_display"];
	(_display getVariable "TAE_specializationControls") params ["_rows", "_counter", "_apply"];
	private _points = 0;
	private _keys = [];
	{
		_x params ["_check", "_key", "_cost"];
		if (cbChecked _check) then {_points = _points + _cost; _keys pushBack _key};
	} forEach _rows;
	_counter ctrlSetText format ["%1/10 points", _points];
	_counter ctrlSetTextColor ([[1, 1, 1, 1], [1, 0.38, 0.32, 1]] select (_points > 10));
	_apply ctrlEnable (_points <= 10);
	_display setVariable ["TAE_specializationSelection", _keys];
};
_display setVariable ["TAE_specializationRefresh", _refresh];
{
	(_x select 0) ctrlAddEventHandler ["CheckedChanged", {
		private _display = ctrlParent (_this select 0);
		[_display] call (_display getVariable "TAE_specializationRefresh");
	}];
} forEach _rows;
_cancel ctrlAddEventHandler ["ButtonClick", {(ctrlParent (_this select 0)) closeDisplay 2}];
_apply ctrlAddEventHandler ["ButtonClick", {
	private _display = ctrlParent (_this select 0);
	(_display getVariable "TAE_specializationContext") params ["_unit", "_gonk"];
	private _id = diag_frameNo;
	private _request = [_unit, _gonk, _display getVariable ["TAE_specializationSelection", false], _id];
	(_display getVariable "TAE_specializationControls") params ["_rows","","_apply"];
	_apply ctrlEnable false;
	_apply ctrlSetText "Saving...";
	{(_x select 0) ctrlEnable false} forEach _rows;
	if (isMultiplayer) then {
		_request remoteExecCall ["TAE_fnc_selectSpecializations", 2];
	} else {
		_request call TAE_fnc_selectSpecializations;
	};
	[{
		params ["_unit","_id"];
		((_unit getVariable ["TAE_specializationReply",[]]) param [0,-1]) == _id
	}, {
		params ["_unit","","_display"];
		(_unit getVariable "TAE_specializationReply") params ["","_ok","_message"];
		if (!isNull _display) then {_display closeDisplay ([2,1] select _ok)};
		hintSilent _message;
	}, [_unit,_id,_display], 10, {
		params ["","","_display"];
		if (!isNull _display) then {_display closeDisplay 2};
		hintSilent "No server confirmation. Reopen the Gonk to check your selection.";
	}] call CBA_fnc_waitUntilAndExecute;
}];
[_display] call _refresh;
