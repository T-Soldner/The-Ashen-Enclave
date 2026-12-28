params ["_unit"];
if (!hasInterface || {_unit != player} || {!local _unit} || {!alive _unit} ||
    {_unit getVariable ["TAE_manualWearables",false]}) exitWith {false};
private _access = _unit getVariable ["TAE_gearAccess",[]];
if ((_access param [0,""]) != "fd" || {!(_access param [2,false,[true]])}) exitWith {false};

// Use the TFAR base radio, not the numbered instance in the ACE export.
private _kit = [
    ["LFP_westarcarabine","","","LFP_westarcarabine_scopesn",["LFP_westarcarabine_Mag",60],[],""],
    [],
    ["knd_westar_bo","","","",["knd_westar_pistol_mag",25],[],""],
    ["tae_uniform_black_seal",[
        ["ACE_IR_Strobe_Item",1],["ACE_surgicalKit",1],["ACE_tourniquet",3],
        ["ACE_splint",3],["ACE_CableTie",3],["ACE_morphine",2],
        ["knd_jetpacks_fuelCan",3,1],["ACE_painkillers",2,10]
    ]],
    ["tae_karr_armor_medium_fd",[
        ["ACE_morphine",2],["TAE_3AS_ThermalDetonator",4,1],["3AS_SmokeWhite",4,1],
        ["LFP_westarcarabine_Mag",25,60],["knd_westar_pistol_mag",4,25]
    ]],
    ["tae_jetpack_JT12",[
        ["ACE_epinephrine",4],["ACE_adenosine",4],["MTI_BactaPatch",20],["MTI_BactaSpray",20],
        ["mti_armoury_props_medical_Bacta_Item_500",2],["mti_armoury_props_medical_Bacta_Item_1000",2],
        ["MTI_catTab_tablet",1],["Laserbatteries",1,1]
    ]],
    "tae_karr_helmet_fd","tgf_facewear_medium_belt",
    ["JMSLLTE_W_TD23_black_F","","","",["Laserbatteries",1],[],""],
    ["ItemMap","ItemGPS","ls_radios_hush98","ItemCompass","ACE_Altimeter","tae_dark_grey_rangefinder"]
];
private _before = getUnitLoadout _unit;
_unit setUnitLoadout [_kit,false];
private _actual = getUnitLoadout _unit;
// Cargo order and TFAR serials can change. Verify the equipped slots separately.
if (([0,2,3,4,5,8] findIf {
    ((_actual select _x) param [0,""]) != ((_kit select _x) select 0)
}) >= 0 || {headgear _unit != (_kit select 6)}) exitWith {
    _unit setUnitLoadout [_before,false];
    systemChat "Foundling kit unavailable. Restoring starting equipment.";
    false
};
[_unit,"TAE_Insignia_House_Karr"] call BIS_fnc_setUnitInsignia;
true
