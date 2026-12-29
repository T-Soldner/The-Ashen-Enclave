params [["_unit", objNull, [objNull]]];
if (!hasInterface || {isNull _unit} || {!(missionNamespace getVariable ["TAE_autoJoinWearables",true])} ||
    {missionNamespace getVariable ["TAE_joinWearableHandled",false]}) exitWith {};

private _apply = {
	params ["_unit"];
	private _label = format ["[TAE Wearables] %1 owner %2",name _unit,clientOwner];
	private _slots = { [uniform _unit, vest _unit, headgear _unit] apply {toLower _x} };
	private _active = {
		!isNull _unit && {_unit isEqualTo player} && {local _unit} && {alive _unit} &&
		{missionNamespace getVariable ["TAE_autoJoinWearables",true]} &&
		{!(missionNamespace getVariable ["TAE_joinWearableHandled",false])}
	};
	private _manual = false;
	private _editing = {
		_unit getVariable ["TAE_manualWearables",false] || {!isNull (findDisplay 602)} ||
		{!isNull (uiNamespace getVariable ["ace_arsenal_display",displayNull])} ||
		{!isNull (uiNamespace getVariable ["BIS_fnc_arsenal_display",displayNull])}
	};
	private _settled = time + 2;
	waitUntil {
		if (call _editing) then {_manual = true};
		time >= _settled || {!(call _active)}
	};
	if !(call _active) exitWith {};
	private _starting = call _slots;
	// Allow both exporter and server refresh cycles, even after an initial empty delivery.
	private _deadline = diag_tickTime + 90;
	private _confirmedFoundling = {
		private _access = _unit getVariable ["TAE_gearAccess",[]];
		(_access param [0,""]) == "fd" && {_access param [2,false,[true]]}
	};
	waitUntil {
		sleep 0.1;
		if (call _editing) then {_manual = true};
		!(call _active) || {diag_tickTime >= _deadline} || {call _confirmedFoundling} ||
		{(_unit getVariable ["TAE_joinWearablePreset",[]]) isEqualTypeParams ["","",""]}
	};
	if !(call _active) exitWith {};
	private _preset = _unit getVariable ["TAE_joinWearablePreset", []];
	private _foundling = call _confirmedFoundling;
	private _report = {
		params ["_result"];
		diag_log format ["%1 %2",_label,_result];
		if (_unit isEqualTo player && {local _unit}) then {
			_unit setVariable ["TAE_wearableReceipt",[clientOwner,_preset,_foundling,_result],if (isServer) then {false} else {2}];
		};
	};
	if (_manual || {call _editing} || {(call _slots) isNotEqualTo _starting}) exitWith {
		["manual gear selection"] call _report;
	};
	if (_foundling) exitWith {
		private _ok = false;
		isNil {
			if (call _active && {!(call _editing)} && {(call _slots) isEqualTo _starting}) then {
				_ok = [_unit] call TAE_fnc_applyFoundlingKit;
				if (_ok) then {missionNamespace setVariable ["TAE_joinWearableHandled",true]};
			};
		};
		[["Foundling kit not applied","verified"] select _ok] call _report;
	};
	if !(_preset isEqualTypeParams ["", "", ""]) exitWith {diag_log format ["%1 no preset after 90s",_label]};
	_preset params ["_uniform", "_vest", "_helmet"];
	if (_preset findIf {_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}} >= 0) exitWith {
		["invalid preset"] call _report;
	};
	private _expected = +_starting;
	{if (_x != "") then {_expected set [_forEachIndex,toLower _x]}} forEach [_uniform,_vest,_helmet];
	private _sameAssignment = {
		!(call _confirmedFoundling) && {(_unit getVariable ["TAE_joinWearablePreset",[]]) isEqualTo _preset}
	};
	// Compare per-container quantities, not cargo order or numbered TFAR instances.
	// Magazine rounds and nested weapon attachments remain part of each key.
	private _radioBase = {
		params ["_item"];
		if !(_item isEqualType "" && {_item != ""}) exitWith {_item};
		private _parent = getText (configFile >> "CfgWeapons" >> _item >> "tf_parent");
		if (_parent == "") then {_item} else {_parent}
	};
	private _contents = {
		params ["_loadout"];
		private _items = createHashMap;
		{
			private _slot = _x;
			{
				private _key = toLower str [_slot,[_x # 0] call _radioBase,_x select [2]];
				_items set [_key,(_items getOrDefault [_key,0]) + (_x # 1)];
			} forEach ((_loadout # _slot) param [1,[]]);
		} forEach [3,4,5];
		private _linked = (_loadout # 9) apply {[_x] call _radioBase};
		private _keys = keys _items;
		_keys sort true;
		[_keys apply {[_x,_items get _x]},toLower str [_loadout select [0,3],(_loadout # 5) param [0,""],_loadout select [7,2],_linked]]
	};
	private _result = "retry limit";
	for "_attempt" from 1 to 4 do {
		if (!(call _active) || {!(call _sameAssignment)}) exitWith {_result = "unit or assignment changed"};
		if (_manual || {call _editing}) exitWith {_result = "manual gear selection"};
		if ((call _slots) isNotEqualTo _starting && {(call _slots) isNotEqualTo _expected}) exitWith {_result = "gear changed"};
		// Keep the snapshot, write and rollback in one unscheduled block.
		private _ok = false;
		isNil {
			if (!(call _active) || {!(call _sameAssignment)} || {call _editing}) exitWith {};
			private _before = getUnitLoadout _unit;
			private _wanted = +_before;
			if (_uniform != "") then {_wanted set [3, [_uniform, (_before select 3) param [1, []]]]};
			if (_vest != "") then {_wanted set [4, [_vest, (_before select 4) param [1, []]]]};
			if (_helmet != "") then {_wanted set [6, _helmet]};
			if (_before isNotEqualTo _wanted) then {_unit setUnitLoadout [_wanted, false]};
			_ok = (call _slots) isEqualTo _expected &&
				{([getUnitLoadout _unit] call _contents) isEqualTo ([_before] call _contents)};
			if (!_ok) then {_unit setUnitLoadout [_before, false]};
		};
		diag_log format ["%1 attempt %2 immediate match=%3 preset=%4",_label,_attempt,_ok,_preset];
		// Detect a late mission loadout reset without restoring stale inventory.
		private _until = diag_tickTime + 2;
		waitUntil {
			sleep 0.1;
			_manual = _manual || {call _editing};
			_manual || {!(call _active)} || {!(call _sameAssignment)} || {diag_tickTime >= _until}
		};
		if !(call _sameAssignment) exitWith {_result = "unit or assignment changed"};
		if (_manual) exitWith {_result = "manual gear selection"};
		if (_ok && {call _active} && {(call _slots) isEqualTo _expected}) exitWith {
			missionNamespace setVariable ["TAE_joinWearableHandled",true];
			_result = "verified";
		};
	};
	[_result] call _report;
	if (_result == "retry limit") then {
		systemChat "Automatic wearable skipped: could not verify the starting loadout.";
	};
};

// Mission init and mod postInit can both request armor. Claim the local unit
// without suspension; a completed script never blocks a later retry.
private _worker = scriptNull;
isNil {
	_worker = _unit getVariable ["TAE_joinWearableWorker",scriptNull];
	if (isNull _worker || {scriptDone _worker}) then {
		_worker = [_unit] spawn _apply;
		_unit setVariable ["TAE_joinWearableWorker",_worker];
	};
};
_worker
