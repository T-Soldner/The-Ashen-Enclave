// Called by KND's Fired handler for the JD-70 only.
params ["_unit", "_weapon", "_muzzle", "_mode", "_ammo", "_magazine", "_projectile"];
if (!local _unit || {_weapon != "knd_rotary"}) exitWith {};
private _pack = backpackContainer _unit;
if !(_pack isKindOf "tae_jetpack_MSEJT4") exitWith {
    deleteVehicle _projectile;
    if (hasInterface && {_unit isEqualTo (call CBA_fnc_currentUnit)}) then {
        hintSilent "The Rancor requires an MS-EJT4 or MS-EJT4 LR jetpack.";
    };
};

if (_mode != "FastAuto" || {!hasInterface} || {_unit isNotEqualTo (call CBA_fnc_currentUnit)}) exitWith {};
if !(missionNamespace getVariable ["CJETPACK_set_fuelOn", false]) exitWith {};

// Convert Jenna's 0.5/220 fuel and 0.35/40 heat to Centurios fractions.
private _state = [_unit] call CJETPACK_fnc_state;
private _cost = (_state get "tank") * (0.5 / 220);
private _fuel = _state get "fuel";
if (_fuel < _cost) exitWith {
    _unit selectWeapon [_weapon, _muzzle, "Full"];
};
private _remaining = _fuel - _cost;
[_unit, _remaining] call CJETPACK_fnc_fuelSet;
private _heat = (_state get "heat") + (0.35 / 40);
[_unit, _heat] call CJETPACK_fnc_setHeat;

// Only a rapid-fire shot can cause failure, never a flight overheat event.
if (_heat < 1) exitWith {
    if (_remaining < _cost) then { _unit selectWeapon [_weapon, _muzzle, "Full"]; };
};

private _bayonet = primaryWeaponItems _unit param [3, ""];
_unit removeWeapon _weapon;
_unit addWeapon "knd_rotary_broken";
if (_bayonet != "") then { _unit addPrimaryWeaponItem _bayonet; };
_unit selectWeapon ["knd_rotary_broken", "knd_rotary_broken", "Full"];
["knd_repulsorevent", [_unit, [0,0,-10]], _unit] call CBA_fnc_targetEvent;
private _failure = createVehicle ["mini_Grenade", [0,0,100], [], 0, "CAN_COLLIDE"];
_failure setPosASL ((getPosASL _unit) vectorAdd [0,0,1]);
triggerAmmo _failure;
