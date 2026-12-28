#include "engineer_specs.hpp"
params [["_assigned", [], [[]]]];
private _engineer = (TAE_ENGINEER_SPECS arrayIntersect _assigned) isNotEqualTo [];

private _engineerOnly = [
	"3as_fusioncutter_f", "3as_fusioncutter_splice_magazine", "3as_fusioncutter_magazine",
	"3as_fusioncutter_dewreck_magazine", "3as_fusioncutter_fortification_magazine"
];

private _rifles = [
	"3AS_A280_F", "3AS_E11", "3AS_E11Stock", "3AS_E5_F", "3AS_A180_F",
	"JMSLLTE_a180", "JMSLLTE_a180stock", "JMSLLTE_a180rifle", "JMSLLTE_a300c", "JMSLLTE_a300",
	"JMSLLTE_a280cr", "JMSLLTE_a475", "JMSLLTE_dh17rifle", "JMSLLTE_dh17",
	"IDA_E10", "IDA_E22", "JMSLLTE_ee3", "JMSLLTE_f78", "IDA_Galaar15", "JLTS_SBB3",
	"ls_weapon_westar35c", "ls_weapon_westar35s", "ls_weapon_zh73", "IDA_DC15S", "IDA_DC15A",
	"IDA_E11D", "knd_ee3B", "LFP_westarcarabine", "LFP_westarcarabinev2"
];
private _sharedAmmo = [
	"TAE_JMSLLTE_HH12_AT_Mag", "TAE_JMSLLTE_HH12_AA_Mag", "TAE_IDA_PLX1_Rocket",
	"TAE_knd_z6rocket", "TAE_knd_z6rocket_AA", "TAE_knd_z6rocket_AT",
	"MineDetector", "Laserbatteries", "ACE_painkillers", "3AS_RPS6_G"
];
private _riflemanBackpacks = ["tae_modular_pack", "tae_modular_pack_female", "tae_modular_pack_engi", "tae_modular_pack_engi_female"];
private _rules = [
	[["phoenix"], ["tae_jetpack_JT12", "tae_jetpack_JT13", "tae_jetpack_MSEJT4", "tae_hondo_JT13",
		"tae_stasik_JT12", "tae_jimothy_JT12", "tae_frenk_JT12", "tae_hades_JT12", "tae_shen_JT12", "tae_edonn_JT13", "tae_andora_JT12"]],
	[["phoenix","communications"], ["tae_jetpack_JT12_LR", "tae_jetpack_JT13_LR", "tae_jetpack_MSEJT4_LR",
		"tae_hondo_JT13_LR", "tae_stasik_JT12_LR", "tae_shen_JT12_LR", "tae_edonn_JT13_LR", "tae_andora_JT12_LR"]],
	[["lancer"], ["tae_jetpack_Z4", "tae_jetpack_Z6", "tae_jetpack_Z12", "tae_nova_Z6"]],
	[["phoenix"], ["knd_jetpacks_fuelCan"]],
	[["lancer"], ["knd_jetpacks_fuelCan"]],
	[["communications"], ["tae_modular_pack_lr", "tae_modular_pack_lr_female"]],
	[["marksman"], ["JLTS_DW32S", "JMSLLTE_T21BlasterRifle", "JMSLLTE_T21BlasterRifle_old",
		"JMSLLTE_T21BBlasterRifle", "JMSLLTE_a310", "mti_armoury_weapon_br_77_wood", "mti_armoury_weapon_br_77_metal", "knd_MK"]],
	[["at_aa"], ["JMSLLTE_HH12_launcher", "IDA_PLX1"]],
	[["grenadier"], ["3AS_A280_GL", "3AS_DP23_GL", "3AS_E11_GL", "IDA_E10_UGL", "IDA_DC15S_UGL",
		"3AS_MPL_F", "mti_armoury_weapon_Bowcaster", "TAE_mti_armoury_mag_Bowcaster_Heavy_2", "knd_EE2"]],
	[["cqc"], ["3AS_DP23_F", "3AS_ScatterGun_F", "JMSLLTE_ee4", "IDA_DC23", "KND_SX21_Base", "knd_ppsh"]],
	[["demo"], ["TAE_DetPack", "HX_AT_Mine_Mag", "mti_armoury_mag_breaching_charge", "mti_armoury_props_misc_clacker_item",
		"ACE_DefusalKit", "ACE_wirecutter", "ACE_Fortify"]],
	[["heavy"], ["3AS_DLT19", "IDA_DLT19", "JMSLLTE_FWMBBlasterRifle", "JMSLLTE_FWMBkBlasterRifle",
		"JMSLLTE_rt97cBlasterRifle", "IDA_M41", "IDA_Z6", "knd_rotary", "IDA_DC15LE", "tae_HPB14"]],
	[["sniper"], ["3AS_DLT19X", "IDA_773Firepuncher", "tae_IQA11a", "IDA_Galaar90", "tae_Galaar90a",
		"IDA_DC15X", "mti_armoury_weapon_NT", "LFP_lw7", "LFP_westarsniper", "tae_Amban"]],
	[["csw"], ["knd_Mortar_carry", "knd_womprat_csw_tripodCarry", "knd_womprat_csw_weaponCarry", "knd_mag_womprat_csw",
		"KND_82mm_HE_Carryable", "KND_82mm_Smoke_Carryable", "KND_82mm_Flare_Carryable", "tae_blaster_turret_packed",
		"tae_autonomous_aa_turret_packed", "tae_autonomous_at_turret_packed", "mti_armoury_mag_paap", "mti_armoury_mag_patp"]],
	[["suas"], ["tae_seeker_droid_packed", "knd_vehicles_drones_reconDrone_throwable", "ACE_UAVBattery", "I_UavTerminal",
		"mti_armoury_drones_mse_packed"]],
	[["suas", "demo"], ["mti_armoury_drones_mse_gmc_packed", "mti_armoury_drones_mse_Spyro_packed"]],
	[["medic"], ["MTI_Medisensor", "adv_aceCPR_AED"]]
];
private _gated = [];
private _allowed = (_rifles + _sharedAmmo + _riflemanBackpacks) apply {toLower _x};
{
	_x params ["_required", "_classes"];
	private _names = _classes apply {toLower _x};
	_gated append _names;
	if ((_required - _assigned) isEqualTo []) then {_allowed append _names};
} forEach _rules;

// Never let the shared Equipment or compatible ammo rules grant Tech gear.
private _tech = call TAE_fnc_techArsenalItems;
private _full = (call TAE_fnc_getArsenalItems) - _tech;
if !("tech" in _assigned) then {
	_tech = [];
};
private _engineerItems = if (_engineer) then {
	_full select {toLower _x in _engineerOnly}
} else {[]};
_full = _full select {!(toLower _x in _engineerOnly)};
private _throw = configFile >> "CfgWeapons" >> "Throw";
private _grenades = [];
{_grenades append getArray (_throw >> _x >> "magazines")} forEach getArray (_throw >> "muzzles");
_grenades = _grenades apply {toLower _x};
private _pistols = _full select {([_x] call BIS_fnc_itemType) isEqualTo ["Weapon", "Handgun"]};
_allowed append (_pistols apply {toLower _x});
private _ammo = [];
{
	if (isClass (configFile >> "CfgWeapons" >> _x)) then {_ammo append (compatibleMagazines _x)};
} forEach _allowed;
_allowed append (_ammo apply {toLower _x});

private _canUseHeDrone = [_assigned] call TAE_fnc_canDetonateDroid;
private _filtered = _full select {
	private _key = toLower _x;
	private _type = ([_x] call BIS_fnc_itemType) param [0, ""];
	private _gl = _key find "ugl_" >= 0 || {_key find "ugl_mk" >= 0} ||
		{_key find "_shell" >= 0 && {_key find "smoke" >= 0 || {_key find "grenade" >= 0} ||
			{_key find "flare" >= 0} || {_key find "rc40" >= 0}}} ||
		{_key find "ace_40mm_" == 0} || {_key find "launchergrenade" >= 0} ||
		{_key find "masterkey_" >= 0} || {_key in ["ace_huntir_m203", "ida_he_riflegrenade"]};
	if (_gl) then {
		// Return a predicate per item; exitWith would terminate the entire select.
		if (_key == "1rnd_rc40_he_shell_rf") then {_canUseHeDrone} else {"grenadier" in _assigned}
	} else {
		if (_key in _gated) then {
			_key in _allowed
		} else {
			_key in _allowed || {_key in _grenades} ||
			{_type in ["Item", "Equipment"]}
		}
	}
};
(_filtered + _engineerItems + _tech) select {[player,_x] call TAE_fnc_canUseGear}
