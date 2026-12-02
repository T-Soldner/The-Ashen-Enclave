params ["_box"];

if (isNull _box) exitWith {};

if (isServer) then {
	clearWeaponCargoGlobal _box;
	clearMagazineCargoGlobal _box;
	clearItemCargoGlobal _box;
	clearBackpackCargoGlobal _box;

	_box setVariable ["ace_dragging_canCarry", false, true];
	_box setVariable ["ace_dragging_canDrag", false, true];
	_box setVariable ["ace_cargo_canLoad", false, true];
	_box setVariable ["ace_cargo_size", -1, true];
};

if !(_box isKindOf "TAE_Full_Restricted_Arsenal_Box") exitWith {
	if (hasInterface) then {
		private _action = [
			"TAE_SpecializationArsenal", "Open Specialization Arsenal", "",
			{params ["", "_player"]; [_player] call TAE_fnc_openSpecializationArsenal},
			{params ["_target", "_player"]; [_player, _target] call ace_common_fnc_canInteractWith}
		] call ace_interact_menu_fnc_createAction;
		[_box, 0, ["ACE_MainActions"], _action] call ace_interact_menu_fnc_addActionToObject;
	};
};

if (isServer) then {
	[_box, true, true] call ace_arsenal_fnc_removeVirtualItems;
	[_box, call TAE_fnc_getArsenalItems, true] call ace_arsenal_fnc_initBox;
};

[_box] spawn {
	params ["_box"];

	waitUntil {
		sleep 0.1;
		isNull _box || {
			private _actions = _box getVariable ["ace_interact_menu_actions", []];
			(_actions findIf { ((_x select 0) select 0) == "ace_arsenal_interaction" }) != -1
		}
	};

	if (isNull _box) exitWith {};

	private _actions = _box getVariable ["ace_interact_menu_actions", []];
	private _arsenalActionIndex = _actions findIf { ((_x select 0) select 0) == "ace_arsenal_interaction" };

	if (_arsenalActionIndex != -1) then {
		private _label = if (_box isKindOf "TAE_Full_Restricted_Arsenal_Box") then {
			"Open Full Restricted Arsenal"
		} else {
			"Open Ashen Enclave Arsenal"
		};
		((_actions select _arsenalActionIndex) select 0) set [1, _label];
		_box setVariable ["ace_interact_menu_actions", _actions];
	};
};
