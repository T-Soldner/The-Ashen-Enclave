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
	private _certifications = +_assignments;
	{
		if (_x isEqualType [] && {count _x == 2}) then {
			_x params ["_uid", "_keys"];
			if (_uid isEqualType "" && {_keys isEqualType []}) then {
				_certifications set [_uid, _keys arrayIntersect (_catalog apply {_x select 0})];
			};
		};
	} forEach getArray (configFile >> "CfgTAESpecializations" >> "certifications");
	TAE_specializationAssignments = _assignments;
	TAE_specializationCertifications = _certifications;
	private _wearables = createHashMap;
	{
		if (_x isEqualTypeParams ["", "", "", ""]) then {
			_x params ["_uid", "_uniform", "_vest", "_helmet"];
			if (_uid != "" && {[_uniform, _vest, _helmet] findIf {
				_x != "" && {!isClass (configFile >> "CfgWeapons" >> _x)}
			} < 0}) then {
				_wearables set [_uid, [_uniform, _vest, _helmet]];
			};
		};
	} forEach getArray (configFile >> "CfgTAEJoinWearables" >> "assignments");
	[{
		(_this select 0) params ["_wearables"];
		{
			private _uid = getPlayerUID _x;
			if (_uid != "") then {
				private _keys = TAE_specializationAssignments getOrDefault [_uid, []];
				if !((_x getVariable ["TAE_assignedSpecializations", 0]) isEqualTo _keys) then {
					_x setVariable ["TAE_assignedSpecializations", _keys, true];
				};
				private _trained = TAE_specializationCertifications getOrDefault [_uid, []];
				private _owner = owner _x;
				private _preset = _wearables getOrDefault [_uid, []];
				if !((_x getVariable ["TAE_joinWearableDelivery", []]) isEqualTo [_owner, _preset]) then {
					_x setVariable ["TAE_joinWearableDelivery", [_owner, _preset]];
					if (_owner == 2) then {
						_x setVariable ["TAE_joinWearablePreset", _preset];
					} else {
						_x setVariable ["TAE_joinWearablePreset", _preset, _owner];
					};
				};
				if !((_x getVariable ["TAE_specializationDelivery", []]) isEqualTo [_owner, _trained]) then {
					_x setVariable ["TAE_specializationDelivery", [_owner, _trained]];
					if (_owner == 2) then {
						_x setVariable ["TAE_trainedSpecializations", _trained];
					} else {
						_x setVariable ["TAE_trainedSpecializations", _trained, _owner];
					};
				};
			};
		} forEach allPlayers;
	}, 2, [_wearables]] call CBA_fnc_addPerFrameHandler;
};

if (hasInterface) then {
	[{
		if (isNull player || {!alive player}) exitWith {};
		private _keys = player getVariable ["TAE_assignedSpecializations", []];
		private _previous = player getVariable ["TAE_specializationTraitsApplied", []];
		if (_keys isEqualTo _previous) exitWith {};
		player setVariable ["TAE_specializationTraitsApplied", _keys];
		private _pilot = "pilot" in _keys;
		private _demo = "demo" in _keys;
		private _medic = "medic" in _keys;
		if (!isNil "mti_common_fnc_setUnitTrait") then {
			{
				_x params ["_trait", "_requirements"];
				private _enabled = (_requirements arrayIntersect _keys) isNotEqualTo [];
				if (_enabled isNotEqualTo ((_requirements arrayIntersect _previous) isNotEqualTo [])) then {
					[player, _trait, _enabled] call mti_common_fnc_setUnitTrait;
				};
			} forEach [["pilot", ["pilot"]], ["tech", ["pilot", "demo"]], ["demo", ["demo"]], ["medic", ["medic"]], ["cqc", ["cqc"]]];
		};
		if (_pilot isNotEqualTo ("pilot" in _previous)) then {
			[player, "pilot", [0, 1] select _pilot] call ls_common_fnc_setSkill;
			player setVariable ["TAE_pilotPermission", _pilot, true];
		};
		if ((_pilot || _demo) isNotEqualTo ("pilot" in _previous || {"demo" in _previous})) then {
			player setUnitTrait ["Engineer", _pilot || _demo];
			player setVariable ["ACE_IsEngineer", [0, 1] select (_pilot || _demo), true];
		};
		if (_demo isNotEqualTo ("demo" in _previous)) then {
			player setUnitTrait ["ExplosiveSpecialist", _demo];
			player setVariable ["ACE_isEOD", [0, 1] select _demo, true];
		};
		if (_medic isNotEqualTo ("medic" in _previous)) then {
			player setUnitTrait ["Medic", _medic];
			player setVariable ["ace_medical_medicClass", [0, 1] select _medic, true];
		};
	}, 2] call CBA_fnc_addPerFrameHandler;
};
