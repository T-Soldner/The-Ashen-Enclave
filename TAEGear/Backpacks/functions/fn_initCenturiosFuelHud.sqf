if (!hasInterface || {isNil "CJETPACK_fnc_hud"} || {!isNil "TAE_centuriosOriginalHud"}) exitWith {};

TAE_centuriosOriginalHud = CJETPACK_fnc_hud;
CJETPACK_fnc_hud = {
	_this call TAE_centuriosOriginalHud;

	// The full HUD has a numeric fuel label; the compact HUD is bar-only.
	if ((missionNamespace getVariable ["CJETPACK_set_hudStyle", 0]) isEqualTo 1) exitWith {};
	if !((uiNamespace getVariable ["CJETPACK_hudVis", []]) param [2, false]) exitWith {};
	private _controls = uiNamespace getVariable ["CJETPACK_hudC", []];
	if (count _controls != 16) exitWith {};
	private _bar = _controls select 13;
	private _label = _controls select 14;
	if (isNull _bar || {isNull _label}) exitWith {};

	private _fraction = progressPosition _bar;
	private _size = (uiNamespace getVariable ["CJETPACK_hudTs", []]) param [0, 0.6];
	_label ctrlSetStructuredText parseText format [
		"<t align='right' size='%1' font='PuristaMedium' color='%4' shadow='1'>%2%3</t>",
		_size, round (_fraction * 100), "%", ["#ffffff", "#ff8a7a"] select (_fraction < 0.1)
	];
};
