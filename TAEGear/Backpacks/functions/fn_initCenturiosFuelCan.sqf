if (!hasInterface) exitWith {};

private _action = [
	"TAE_RefuelCenturiosFromCan",
	"Refuel Centurios Jetpack from Can",
	"\z\ace\addons\refuel\ui\icon_refuel_interact.paa",
	{
		params ["", "_player"];
		[_player] call TAE_fnc_refuelCenturiosFromCan;
	},
	{
		params ["", "_player"];
		([_player] call TAE_fnc_centuriosFuelCanAmount) > 0
	}
] call ace_interact_menu_fnc_createAction;

["CAManBase", 1, ["ACE_SelfActions", "ACE_Equipment"], _action, true] call ace_interact_menu_fnc_addActionToClass;

[
	"knd_jetpacks_fuelCan", "CONTAINER", "Refuel Centurios Jetpack", [],
	"\z\ace\addons\refuel\ui\icon_refuel_interact.paa",
	[
		{params ["_unit"]; ([_unit] call TAE_fnc_centuriosFuelCanAmount) > 0},
		{params ["_unit"]; [_unit] call CJETPACK_fnc_hasJetpack}
	],
	{params ["_unit"]; [_unit] call TAE_fnc_refuelCenturiosFromCan; false},
	false, [], "TAE_RefuelCenturiosFromInventory", false
] call CBA_fnc_addItemContextMenuOption;
