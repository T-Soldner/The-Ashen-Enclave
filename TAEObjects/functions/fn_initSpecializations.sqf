#include "engineer_specs.hpp"
if (isServer) then {
    TAE_specializationAssignments = createHashMap;
    TAE_specializationCertifications = createHashMap;
    TAE_personnelDefaults = createHashMap;
    TAE_personnelWearables = createHashMap;
    TAE_personnelAccess = createHashMap;
    TAE_personnelStatus = "Waiting for personnel data";
    if (isClass (configFile >> "CfgPatches" >> "TAEPersonnel")) then {
        call TAEPersonnel_fnc_refresh;
        [{
            call TAEPersonnel_fnc_refresh;
            {[_x] call TAE_fnc_deliverPersonnel} forEach allPlayers;
        },30] call CBA_fnc_addPerFrameHandler;
    } else {
        call TAE_fnc_loadLegacyPersonnel;
    };
    {[_x] call TAE_fnc_deliverPersonnel} forEach allPlayers;
    addMissionEventHandler ["EntityRespawned", {
        params ["_new"];
        if (_new isKindOf "CAManBase") then {
            [{_this call TAE_fnc_deliverPersonnel},[_new]] call CBA_fnc_execNextFrame;
        };
    }];
    addMissionEventHandler ["PlayerConnected", {
        params ["","_uid"];
        if (_uid != "") then {
            [{params ["_uid"]; (allPlayers findIf {getPlayerUID _x == _uid}) >= 0},{
                params ["_uid"];
                {if (getPlayerUID _x == _uid) exitWith {[_x] call TAE_fnc_deliverPersonnel}} forEach allPlayers;
            },[_uid],60] call CBA_fnc_waitUntilAndExecute;
        };
    }];
    // Repair missed locality changes and long lobby waits within the wearable startup window.
    [{{[_x] call TAE_fnc_deliverPersonnel} forEach allPlayers},12] call CBA_fnc_addPerFrameHandler;
};

if (hasInterface) then {
	// UAV connections are local to the operator, even on a dedicated server.
	["TAE_removeDroidsmithTerminal", {
		params ["_unit"];
		if (_unit != player || {!local _unit} || {!alive _unit}) exitWith {};
		if ((assignedItems _unit) findIf {_x == "I_UavTerminal"} < 0) exitWith {};
		_unit connectTerminalToUAV objNull;
		_unit unlinkItem "I_UavTerminal";
	}] call CBA_fnc_addEventHandler;
	// Shared GL crates and transfers bypass the specialization arsenal.
	["CAManBase", "FiredMan", {
		params ["_unit", "", "", "", "", "_magazine", "_projectile"];
		if (_unit != player || {toLower _magazine != "1rnd_rc40_he_shell_rf"}) exitWith {};
		if !([] call TAE_fnc_canDetonateDroid) then {
			deleteVehicle _projectile;
			hintSilent "RC40 HE requires Droidsmith and Demolitions.";
		};
	}] call CBA_fnc_addClassEventHandler;
    ["ace_arsenal_displayOpened", {
        player setVariable ["TAE_manualWearables",true];
    }] call CBA_fnc_addEventHandler;
    // Observe manual inventory changes during the initial loadout settling period too.
    [{time > 0 && {!isNull player} && {local player} && {alive player}}, {
        player addEventHandler ["InventoryOpened", {
            (_this # 0) setVariable ["TAE_manualWearables",true];
            false
        }];
        [player] call TAE_fnc_applyJoinWearable;
    }] call CBA_fnc_waitUntilAndExecute;
	[{
		if (isNull player || {!alive player}) exitWith {};
		private _keys = player getVariable ["TAE_assignedSpecializations", []];
		private _previous = player getVariable ["TAE_specializationTraitsApplied", []];
		if (_keys isEqualTo _previous) exitWith {};
		player setVariable ["TAE_specializationTraitsApplied", _keys];
		private _pilot = "pilot" in _keys;
		private _demo = "demo" in _keys;
		private _medic = "medic" in _keys;
		private _engineerSpecs = TAE_ENGINEER_SPECS;
		private _engineer = (_engineerSpecs arrayIntersect _keys) isNotEqualTo [];
		if (!isNil "mti_common_fnc_setUnitTrait") then {
			{
				_x params ["_trait", "_requirements"];
				private _enabled = (_requirements arrayIntersect _keys) isNotEqualTo [];
				if (_enabled isNotEqualTo ((_requirements arrayIntersect _previous) isNotEqualTo [])) then {
					[player, _trait, _enabled] call mti_common_fnc_setUnitTrait;
				};
			} forEach [["pilot", ["pilot"]], ["tech", _engineerSpecs], ["demo", ["demo"]], ["medic", ["medic"]], ["cqc", ["cqc"]]];
		};
		if (_pilot isNotEqualTo ("pilot" in _previous)) then {
			[player, "pilot", [0, 1] select _pilot] call ls_common_fnc_setSkill;
			player setVariable ["TAE_pilotPermission", _pilot, true];
		};
		if (_engineer isNotEqualTo ((_engineerSpecs arrayIntersect _previous) isNotEqualTo [])) then {
			player setUnitTrait ["Engineer", _engineer];
			player setVariable ["ACE_IsEngineer", [0, 1] select _engineer, true];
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
