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
if !((_unit getVariable ["TAE_assignedSpecializations", 0]) isEqualTo _keys) then {
    _unit setVariable ["TAE_assignedSpecializations",_keys,true];
};
private _access = TAE_personnelAccess getOrDefault [_uid,["fd",""]];
private _delivery = [_owner,_uid,_trained,_preset,_status,_access];
if (_delivery isEqualTo (_unit getVariable ["TAE_personnelDelivery",[]])) exitWith {};
_unit setVariable ["TAE_personnelDelivery",_delivery];
private _target = if (_owner == 2) then {false} else {_owner};
_unit setVariable ["TAE_gearAccess",_access,_target];
_unit setVariable ["TAE_joinWearablePreset",_preset,_target];
_unit setVariable ["TAE_trainedSpecializations",_trained,_target];
_unit setVariable ["TAE_personnelStatus",_status,_target];
