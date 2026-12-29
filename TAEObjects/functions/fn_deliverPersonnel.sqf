#include "engineer_specs.hpp"
params ["_unit"];
if (!isServer || {isNull _unit} || {!isPlayer _unit} || {isNil "TAE_personnelDefaults"}) exitWith {};
private _owner = owner _unit;
if (_owner < 2) exitWith {};
private _uid = getPlayerUID _unit;
if (_uid == "") exitWith {};
private _keys = TAE_specializationAssignments getOrDefault [_uid, []];
private _trained = TAE_specializationCertifications getOrDefault [_uid, []];
private _preset = TAE_personnelWearables getOrDefault [_uid, []];
private _status = TAE_personnelStatus;
if (_status == "") then {
    _status = if !(_uid in TAE_personnelDefaults) then {"No personnel record"} else {
        if (_trained isEqualTo []) then {"No certifications assigned"} else {"Personnel record loaded"}
    };
};
// The primary selection can change even if the rest of the personnel delivery is cached.
private _previousKeys = _unit getVariable ["TAE_assignedSpecializations", 0];
if (_previousKeys isNotEqualTo _keys) then {
    _unit setVariable ["TAE_assignedSpecializations",_keys,true];
    // Do not strip mission gear on first delivery or run the Gonk's full loadout reset here.
    if (_previousKeys isEqualType [] && {alive _unit}) then {
        if ((TAE_ENGINEER_SPECS arrayIntersect _keys) isEqualTo [] && {handgunWeapon _unit == "3AS_FusionCutter_F"}) then {
            _unit removeWeaponGlobal (handgunWeapon _unit);
        };
        if ("suas" in _previousKeys && {!("suas" in _keys)}) then {
            ["TAE_removeDroidsmithTerminal", [_unit], _unit] call CBA_fnc_targetEvent;
        };
    };
};
private _access = TAE_personnelAccess getOrDefault [_uid,["fd",""]];
private _delivery = [_owner,_uid,_trained,_preset,_status,_access];
private _target = if (_owner == 2) then {false} else {_owner};
private _foundling = (_access param [0,""]) == "fd" && {_access param [2,false,[true]]};
private _receipt = [_owner, _preset, _foundling];
if (_delivery isEqualTo (_unit getVariable ["TAE_personnelDelivery",[]])) exitWith {
    // A client outcome is diagnostic only. Never use it to grant permissions.
    if (_unit getVariable ["TAE_wearablePending",false]) then {
        private _ack = _unit getVariable ["TAE_wearableReceipt",[]];
        if (_ack isEqualTypeParams [0,[],true,""] && {(_ack select [0,3]) isEqualTo _receipt}) exitWith {
            _unit setVariable ["TAE_wearablePending",false];
            diag_log format ["[TAE Wearables] %1 owner %2 application: %3",name _unit,_owner,_ack # 3];
        };
        if (diag_tickTime >= (_unit getVariable ["TAE_wearableDeadline",0])) exitWith {
            _unit setVariable ["TAE_wearablePending",false];
            diag_log format ["[TAE Wearables] %1 owner %2 no application confirmation",name _unit,_owner];
        };
        _unit setVariable ["TAE_gearAccess",_access,_target];
        _unit setVariable ["TAE_joinWearablePreset",_preset,_target];
    };
};
private _previous = _unit getVariable ["TAE_personnelDelivery",[]];
if ((_previous select [0,2]) isNotEqualTo [_owner,_uid] || {(_previous param [3,[]]) isNotEqualTo _preset} ||
    {((_previous param [5,[]]) param [2,false,[true]]) isNotEqualTo _foundling}) then {
    _unit setVariable ["TAE_wearableReceipt",[]];
    _unit setVariable ["TAE_wearablePending",_foundling || {_preset isEqualTypeParams ["","",""]}];
    _unit setVariable ["TAE_wearableDeadline",diag_tickTime + 110];
};
_unit setVariable ["TAE_personnelDelivery",_delivery];
_unit setVariable ["TAE_gearAccess",_access,_target];
_unit setVariable ["TAE_joinWearablePreset",_preset,_target];
_unit setVariable ["TAE_trainedSpecializations",_trained,_target];
_unit setVariable ["TAE_personnelStatus",_status,_target];
