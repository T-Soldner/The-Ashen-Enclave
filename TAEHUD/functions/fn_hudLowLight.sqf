params [["_stop", false], ["_step", 0]];
if (!hasInterface) exitWith {};

private _last = missionNamespace getVariable ["TAE_HUD_lowLightAperture", -1];
apertureParams params ["", "_forced", "_scene", "", "_customMin", "_customStd", "_customMax", "", "_customForced"];
// Fixed aperture also sets HDR's custom range; live aperture can lag the command.
private _owns = _last > 0 && {
	if (_customForced) then {
		[_customMin, _customStd, _customMax] findIf {abs (_x - _last) > 0.01} < 0
	} else {_forced}
};
private _level = missionNamespace getVariable ["TAE_HUD_lowLightStrengthOverride", 45];
private _display = uiNamespace getVariable ["TAE_HUD_display", displayNull];
if (_step != 0 && {!isNull _display}) then {
	_level = (_level + _step) max 0 min 80;
	missionNamespace setVariable ["TAE_HUD_lowLightStrengthOverride", _level];
};
private _requested = missionNamespace getVariable ["TAE_HUD_lowLightRequested", false];
if (!isNull _display && {!_stop}) then {
	private _status = _display displayCtrl 1101;
	private _label = if (_requested) then {(format ["LOW LIGHT: %1", _level]) + "%"} else {"LOW LIGHT: OFF"};
	if (ctrlText _status != _label) then {_status ctrlSetText _label};
};
private _strength = _level / 100;
private _visorView = cameraView isEqualTo "INTERNAL" ||
	{cameraView isEqualTo "GUNNER" && {isNull objectParent player}};
private _wanted = !_stop && {_requested} &&
	{!isNull _display} &&
	{alive player && {cameraOn isEqualTo player} && {_visorView}} &&
	{currentVisionMode player isEqualTo 0} && {isNull curatorCamera} && {_strength > 0};
if (!_wanted) exitWith {
	if (_owns) then {setAperture -1};
	missionNamespace setVariable ["TAE_HUD_lowLightAperture", -1];
};

// Yield to forced exposure from the mission or another visor system.
if (!_owns && {_forced || {_customForced}}) exitWith {
	missionNamespace setVariable ["TAE_HUD_lowLightAperture", -1];
};

private _target = _scene - ((_scene - 0.12) max 0) * _strength;
if (_target >= _scene) exitWith {
	if (_owns) then {setAperture -1};
	missionNamespace setVariable ["TAE_HUD_lowLightAperture", -1];
};
if (!_owns || {abs (_target - _last) > (0.005 max (_last * 0.03))}) then {
	setAperture _target;
	missionNamespace setVariable ["TAE_HUD_lowLightAperture", _target];
};
