if (!hasInterface) exitWith {};

[{
	// The full HUD has a numeric fuel label; the compact HUD is bar-only.
	(uiNamespace getVariable ["TAE_centuriosFuelOverlay", [controlNull, controlNull]]) params ["_anchor", "_overlay"];
	private _controls = uiNamespace getVariable ["CJETPACK_hudC", []];
	if (count _controls != 16) exitWith {
		if (!isNull _overlay) then {ctrlDelete _overlay};
		if (!isNull _anchor) then {_anchor ctrlShow true};
		uiNamespace setVariable ["TAE_centuriosFuelOverlay", nil];
	};
	private _bar = _controls select 13;
	private _label = _controls select 14;
	if (isNull _bar || {isNull _label}) exitWith {
		if (!isNull _overlay) then {ctrlDelete _overlay};
	};
	if (_label != _anchor || {isNull _overlay}) then {
		if (!isNull _overlay) then {ctrlDelete _overlay};
		_overlay = (ctrlParent _label) ctrlCreate ["RscStructuredText", -1];
		_overlay ctrlSetPosition (ctrlPosition _label);
		_overlay ctrlCommit 0;
		uiNamespace setVariable ["TAE_centuriosFuelOverlay", [_label, _overlay]];
	};
	_label ctrlShow false;
	private _visible = (uiNamespace getVariable ["CJETPACK_hudVis", []]) param [2, false];
	_overlay ctrlShow _visible;
	if (!_visible) exitWith {};

	private _fraction = progressPosition _bar;
	private _size = (uiNamespace getVariable ["CJETPACK_hudTs", []]) param [0, 0.6];
	private _state = [_size, round (_fraction * 100), _fraction < 0.1];
	if (_state isEqualTo (_overlay getVariable ["TAE_fuelTextState", []])) exitWith {};
	_overlay setVariable ["TAE_fuelTextState", _state];
	_overlay ctrlSetStructuredText parseText format [
		"<t align='right' size='%1' font='PuristaMedium' color='%4' shadow='1'>%2%3</t>",
		_size, round (_fraction * 100), "%", ["#ffffff", "#ff8a7a"] select (_fraction < 0.1)
	];
}, 0] call CBA_fnc_addPerFrameHandler;
