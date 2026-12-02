if (isServer) then {
	private _catalog = call TAE_fnc_specializationCatalog;
	private _assignments = createHashMap;
	{
		if (_x isEqualType [] && {count _x == 2}) then {
			_x params ["_uid", "_keys"];
			if (_uid isEqualType "" && {_keys isEqualType []}) then {
				private _valid = _keys arrayIntersect (_catalog apply {_x select 0});
				private _points = 0;
				{if ((_x select 0) in _valid) then {_points = _points + (_x select 2)}} forEach _catalog;
				if (_points <= 9) then {_assignments set [_uid, _valid]};
			};
		};
	} forEach getArray (configFile >> "CfgTAESpecializations" >> "assignments");
	[{
		(_this select 0) params ["_assignments"];
		{
			private _uid = getPlayerUID _x;
			if (_uid != "") then {
				private _keys = _assignments getOrDefault [_uid, []];
				if !((_x getVariable ["TAE_assignedSpecializations", 0]) isEqualTo _keys) then {
					_x setVariable ["TAE_assignedSpecializations", _keys, true];
				};
			};
		} forEach allPlayers;
	}, 2, [_assignments]] call CBA_fnc_addPerFrameHandler;
};

if (hasInterface) then {
	[{
		if (isNull player || {!alive player}) exitWith {};
		private _keys = player getVariable ["TAE_assignedSpecializations", []];
		if (_keys isEqualTo [] || {player getVariable ["TAE_specializationTraitsApplied", false]}) exitWith {};
		player setVariable ["TAE_specializationTraitsApplied", true];
		private _pilot = "pilot" in _keys;
		private _demo = "demo" in _keys;
		private _medic = "medic" in _keys;
		if (!isNil "mti_common_fnc_setUnitTrait") then {
			{
				_x params ["_trait", "_enabled"];
				if (_enabled) then {[player, _trait, true] call mti_common_fnc_setUnitTrait};
			} forEach [["pilot", _pilot], ["tech", _pilot || _demo], ["demo", _demo], ["medic", _medic], ["cqc", "cqc" in _keys]];
		};
		if (_pilot) then {
			[player, "pilot", 1] call ls_common_fnc_setSkill;
			player setVariable ["TAE_pilotPermission", true, true];
		};
		if (_pilot || _demo) then {
			player setUnitTrait ["Engineer", true];
			player setVariable ["ACE_IsEngineer", 1, true];
		};
		if (_demo) then {
			player setUnitTrait ["ExplosiveSpecialist", true];
			player setVariable ["ACE_isEOD", 1, true];
		};
		if (_medic) then {
			player setUnitTrait ["Medic", true];
			player setVariable ["ace_medical_medicClass", 1, true];
		};
	}, 2] call CBA_fnc_addPerFrameHandler;
};
