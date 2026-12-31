params ["_unit","_item"];
private _key = toLower _item;
if (_key find "tae_" != 0) exitWith {true};
// NVG-slot accessories are shared, even when named after a member or helmet.
if (getNumber (configFile >> "CfgWeapons" >> _item >> "type") == 4096) exitWith {true};
private _parts = _key splitString "_";
private _family = _parts param [1,""];
private _variant = _parts param [2,""];
if !("armor" in _parts || {"helmet" in _parts} ||
    {_variant in ["jt12","jt13","z6","z12","z4","msejt4"] && {_family != "jetpack"}}) exitWith {true};

(_unit getVariable ["TAE_gearAccess",["fd",""]]) params ["_rank","_clan"];
if (_family == "karr") exitWith {
    // Keep saved loadouts usable after promotion without unlocking higher ranks.
    private _ranks = ["fd","mr","ma","mm","mv"];
    private _required = _ranks find (_parts select (count _parts - 1));
    _required >= 0 && {_required <= (_ranks find _rank)}
};
if (_rank == "fd") exitWith {false};
if (_family in ["acklay","rook","kell","shyyyo"]) exitWith {_family == _clan};

// Personal variants share the owner tag of a private vest or helmet assignment.
private _preset = _unit getVariable ["TAE_joinWearablePreset",[]];
private _assigned = [_preset param [1,""],_preset param [2,""]];
(_assigned findIf {
    private _tags = (toLower _x) splitString "_";
    (_tags param [0,""]) == "tae" && {(_tags param [1,""]) == _family} &&
        {"armor" in _tags || {"helmet" in _tags}}
}) >= 0
