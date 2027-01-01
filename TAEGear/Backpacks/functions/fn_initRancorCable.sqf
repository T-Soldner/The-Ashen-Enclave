if (!hasInterface) exitWith {};

TAE_updateRancorCable = {
    private _unit = call CBA_fnc_currentUnit;
    if (isNull _unit || {!local _unit}) exitWith {};
    private _pack = backpackContainer _unit;
    private _old = missionNamespace getVariable ["TAE_rancorCablePack", objNull];
    if (!isNull _old && {_old != _pack} && {isNull objectParent _old}) then {
        _old setObjectTextureGlobal [1, ""];
    };
    TAE_rancorCablePack = objNull;
    if !(_pack isKindOf "tae_jetpack_MSEJT4") exitWith {};

    TAE_rancorCablePack = _pack;
    private _texture = ["", "\y\knd\addons\rotary\backpack\rotarybackpack_co.paa"] select (primaryWeapon _unit == "knd_rotary");
    if ((getObjectTextures _pack param [1, ""]) != _texture) then {
        _pack setObjectTextureGlobal [1, _texture];
    };
};
["loadout", TAE_updateRancorCable, true] call CBA_fnc_addPlayerEventHandler;
["unit", TAE_updateRancorCable] call CBA_fnc_addPlayerEventHandler;
