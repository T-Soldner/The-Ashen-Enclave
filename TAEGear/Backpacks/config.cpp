#include "arsenal_macros.hpp"

class CfgPatches {
	class TAEGear_Backpacks {
		addonRootClass = "TAEGear";
		requiredVersion = 1.60;
		requiredAddons[] = { "jen_jetpacks_core", "jen_jetpacks_compat_ace", "cjetpack_main", "ace_interact_menu", "knd_jetpacks", "knd_rotary", "knd_gadgets_core", "tgf_backpacks", "JLTS_optionals_TFARBeta_compat", "IDA_Ammo", "3AS_Weapons", "JLTS_weapons_DW32S" };
		units[] = { 
			"tae_jetpack_Z6",
			"tae_jetpack_z12",
			"tae_jetpack_JT12",
			"tae_jetpack_JT12_LR",
			"tae_jetpack_JT13",
			"tae_jetpack_JT13_LR",
			"tae_jetpack_MSEJT4",
			"tae_jetpack_MSEJT4_LR",
			"tae_jetpack_Z4",
			"tae_hondo_JT13",
			"tae_hondo_JT13_LR",
			"tae_stasik_JT12",
			"tae_andora_JT12",
			"tae_andora_JT12_LR",
			"tae_jimothy_JT12",
			"tae_frenk_JT12",
			"tae_hades_JT12",
			"tae_shen_JT12",
			"tae_shen_JT12_LR",
			"tae_stasik_JT12_LR",
			"tae_edonn_JT13_LR",
			"tae_edonn_JT13",
			"tae_nova_Z6"
		};
		weapons[] = { };
	};
};

class CfgFunctions {
	// Centurios rejects swimmers before its canStart hooks run.
	class CJETPACK {
		class main {
			class canStart { file = "TAEGear\Backpacks\functions\fn_centuriosCanStart.sqf"; };
		};
	};
	// Replace only KND's Rancor callback; keep its fired dispatcher and repair events.
	class knd {
		class Functions {
			class rancorEH { file = "TAEGear\Backpacks\functions\fn_rancorFired.sqf"; };
		};
	};
	class TAE {
		class JetpackFuel {
			file = "TAEGear\Backpacks\functions";
			class centuriosNativeCanStart { file = "\cjetpack_main\functions\fn_canStart.sqf"; };
			class centuriosWaterLaunchPos {};
			class initCenturiosWaterLaunch { postInit = 1; };
			class centuriosFuelCanAmount {};
			class refuelCenturiosFromCan {};
			class initCenturiosFuelCan { postInit = 1; };
			class initCenturiosFuelHud { postInit = 1; };
			class initCenturiosChestpackLimit { postInit = 1; };
			class initCenturiosHwfCompat { postInit = 1; };
			class initRancorCable { postInit = 1; };
			class initAlternativeRunLimit { postInit = 1; };
		};
	};
};

class XtdGearModels {
	class CfgVehicles {
		class TAE_standard_Jetpacks {
			label = "Standard Jetpacks";
			author = "TAE Aux Mod Team";
			options[] = { "role", "lr" };

			class role {
				alwaysSelectable = 1;
				label = "Role";
				values[] = { "JT13", "JT12", "MSEJT4", "Z6", "Z12", "Z4" };

				class Z6 {
					label = "Z-6";
				};

				class Z12 {
					label = "Z-12";
				};

				class JT12 {
					label = "JT-12";
				};

				class JT13 {
					label = "JT-13";
				};

				class MSEJT4 {
					label = "MS-EJT4";
				};

				class Z4 {
					label = "Z-4";
				};
			};

			class lr {
				alwaysSelectable = 1;
				label = "LR";
				values[] = { "Yes", "No" };

				class Yes {
					label = "Yes";
				};

				class No {
					label = "No";
				};
			};
		};
		
		class TAE_standard_Backpacks {
			label = "Standard Backpacks";
			author = "TAE Aux Mod Team";
			options[] = { "role", "Sex" };

			class role {
				alwaysSelectable = 1;
				label = "Role";
				values[] = { "Standard", "Communications", "Engineer" };

				class Standard {
					label = "Standard";
				};

				class Communications {
					label = "Comms";
				};

				class Engineer {
					label = "Engineer";
				};
			};

			class Sex {
				alwaysSelectable = 1;
				label = "Sex";
				values[] = { "Male", "Female" };

				class Male {
					label = "Male";
				};

				class Female {
					label = "Female";
				};
			};
		};

		class TAE_custom_Backpacks {
			label = "Custom Backpacks";
			author = "TAE Aux Mod Team";
			options[] = { "owner", "LR" };

			class owner {
				alwaysSelectable = 1;
				label = "Owner";
				values[] = { "Hondo", "Stasik", "Edonn", "Nova", "Jimothy", "Frenk", "Hades", "Andora", "Shen" };
				class Shen { label = "Shen"; };
				class Andora { label = "Andora"; };
				class Hades { label = "Hades"; };
				class Frenk { label = "Frenk"; };
				class Jimothy { label = "Jimothy"; };

				class Hondo {
					label = "Hondo";
				};

				class Stasik {
					label = "Stasik";
				};

				class Edonn {
					label = "Edonn";
				};

				class Nova {
					label = "Nova";
				};
			};

			class LR {
				alwaysSelectable = 1;
				label = "LR";
				values[] = { "Yes", "No" };

				class Yes {
					label = "Yes";
				};

				class No {
					label = "No";
				};
			};
		};

	};
};

class XtdGearInfos {
	class CfgVehicles {
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_frenk_JT12, "Frenk", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_hades_JT12, "Hades", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_shen_JT12, "Shen", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_shen_JT12_LR, "Shen", "Yes")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_jimothy_JT12, "Jimothy", "No")
		//Jetpacks
		TAE_JETPACK_ARSENAL(tae_jetpack_Z6, "Z6", "No")
		TAE_JETPACK_ARSENAL(tae_jetpack_z12, "Z12", "No")
		TAE_JETPACK_ARSENAL(tae_jetpack_JT12, "JT12", "No")
		TAE_JETPACK_ARSENAL(tae_jetpack_JT12_LR, "JT12", "Yes")
		TAE_JETPACK_ARSENAL(tae_jetpack_JT13, "JT13", "No")
		TAE_JETPACK_ARSENAL(tae_jetpack_JT13_LR, "JT13", "Yes")
		TAE_JETPACK_ARSENAL(tae_jetpack_MSEJT4, "MSEJT4", "No")
		TAE_JETPACK_ARSENAL(tae_jetpack_MSEJT4_LR, "MSEJT4", "Yes")
		TAE_JETPACK_ARSENAL(tae_jetpack_Z4, "Z4", "No")
		
		//Backpacks
		TAE_BACKPACK_ARSENAL(tae_modular_pack, "Standard", "Male")
		TAE_BACKPACK_ARSENAL(tae_modular_pack_female, "Standard", "Female")
		TAE_BACKPACK_ARSENAL(tae_modular_pack_lr, "Communications", "Male")
		TAE_BACKPACK_ARSENAL(tae_modular_pack_lr_female, "Communications", "Female")
		TAE_BACKPACK_ARSENAL(tae_modular_pack_engi, "Engineer", "Male")
		TAE_BACKPACK_ARSENAL(tae_modular_pack_engi_female, "Engineer", "Female")

		//Custom Backpacks
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_hondo_JT13, "Hondo", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_hondo_JT13_LR, "Hondo", "Yes")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_stasik_JT12, "Stasik", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_andora_JT12, "Andora", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_andora_JT12_LR, "Andora", "Yes")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_stasik_JT12_LR, "Stasik", "Yes")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_edonn_JT13_LR, "Edonn", "Yes")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_edonn_JT13, "Edonn", "No")
		TAE_CUSTOM_BACKPACK_ARSENAL(tae_nova_Z6, "Nova", "No")

	};
};

class CfgVehicles {
	class Man;
	class CAManBase: Man {
		class ACE_SelfActions {
			class ACE_Equipment {
				class jen_jetpacks_compat_ace_refuelParent {
					condition = "([_player] call jen_jetpacks_core_fnc_hasJetpack) && {[_player] call jen_jetpacks_compat_ace_fnc_canRefuel}";
				};
			};
		};
	};
	class Bag_Base;
	class tae_jetpack : Bag_Base {
		scope = 1;
		displayName = "TAE base";
		picture = "\y\knd\addons\jetpacks\tx\JT12_icon_co.paa";
		maximumload = 250;
		mass = 60;
		jen_jetpacks_core_isJetpack = 0;
	};
	
	// Base Jetpacks
	class tae_jetpack_centurios_base : tae_jetpack {
		CJETPACK_isJetpack = 1;
		CJETPACK_fuelCapacityCoef = 0.1;
		CJETPACK_heatTimeCoef = 0.5;
	};
	class tae_jetpack_JT13 : tae_jetpack_centurios_base {
		displayName = "JT-13 Jetpack";
		scope = 2;
		picture = "\y\knd\addons\jetpacks\tx\jt13\JT13_icon_co.paa";
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\JT13.p3d";
		hiddenselections[] = {"camo1"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\jt13\camo1_co.paa"};
	};
	class tae_jetpack_JT13_LR : tae_jetpack_JT13 {
		displayName = "JT-13 LR Jetpack";
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\JT13RTO.p3d";
		hiddenselections[] = {"camo1"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\jt13RTO\camo1_co.paa"};
		tf_dialog = "JLTS_clone_rto_radio_dialog";
		tf_dialogUpdate = "call TFAR_fnc_updateLRDialogToChannel;";
		tf_encryptionCode = "tf_independent_radio_code";
		tf_hasLRradio = 1;
		tf_range = 30000;
		tf_subtype = "digital_lr";
	};
	class tae_jetpack_JT12 : tae_jetpack_centurios_base {
		displayName = "JT-12 Jetpack";
		scope = 2;
		picture = "\y\knd\addons\jetpacks\tx\JT12_icon_co.paa";
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\JT12.p3d";
		CJETPACK_nozzlePoints[] = {"effect_left", "effect_right"};
		CJETPACK_nozzleOffsetLeft[] = {-0.03, 0, 0};
		CJETPACK_nozzleOffsetRight[] = {0.03, 0, 0};
		hiddenselections[] = {"rocket","pack"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa","\y\knd\addons\jetpacks\tx\jt12\pack_co.paa"};
	};
	class tae_jetpack_JT12_LR : tae_jetpack_JT12 {
		displayName = "JT-12 LR Jetpack";
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\JT12RTO.p3d";
		hiddenselections[] = {"rocket","pack"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa","\y\knd\addons\jetpacks\tx\jt12RTO\pack_co.paa"};
		tf_dialog = "JLTS_clone_rto_radio_dialog";
		tf_dialogUpdate = "call TFAR_fnc_updateLRDialogToChannel;";
		tf_encryptionCode = "tf_independent_radio_code";
		tf_hasLRradio = 1;
		tf_range = 30000;
		tf_subtype = "digital_lr";
	};
	class tae_jetpack_MSEJT4 : tae_jetpack_centurios_base {
		displayName = "MS-EJT4 Jetpack";
		scope = 2;
		picture = "\y\knd\addons\rotary\data\backpack_picture_co.paa";
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\rotary\backpack\knd_rotarybackpack.p3d";
		CJETPACK_nozzleOffsetLeft[] = {-0.03, 0, 0.07};
		CJETPACK_nozzleOffsetRight[] = {0.03, 0, 0.07};
		hiddenselections[] = {"camo1","camo2"};
		hiddenselectionstextures[] = {
			"\y\knd\addons\rotary\backpack\rotarybackpack_co.paa",
			""
		};
	};
	class tae_jetpack_MSEJT4_LR : tae_jetpack_MSEJT4 {
		displayName = "MS-EJT4 LR Jetpack";
		tf_dialog = "JLTS_clone_rto_radio_dialog";
		tf_dialogUpdate = "call TFAR_fnc_updateLRDialogToChannel;";
		tf_encryptionCode = "tf_independent_radio_code";
		tf_hasLRradio = 1;
		tf_range = 30000;
		tf_subtype = "digital_lr";
	};
	class tae_jetpack_Z6 : tae_jetpack_centurios_base {
		displayName = "Z-6 Jetpack";
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\Z6.p3d";
		CJETPACK_nozzlePoints[] = {"effect_left", "effect_right"};
		CJETPACK_nozzleOffsetLeft[] = {-0.11, 0, 0.02};
		CJETPACK_nozzleOffsetRight[] = {0.11, 0, 0.02};
		hiddenselections[] = {"rocket","pack"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\Z6\Rocket_co.paa","\y\knd\addons\jetpacks\tx\Z6\pack_co.paa"};
		knd_isRocketJetpack = 1;
	};
	class tae_jetpack_z12 : tae_jetpack_centurios_base {
		displayName = "Z-12 Jetpack";
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\Z12.p3d";
		CJETPACK_nozzlePoints[] = {"effect_left", "effect_right"};
		CJETPACK_nozzleOffsetLeft[] = {-0.03, 0, -0.05};
		CJETPACK_nozzleOffsetRight[] = {0.03, 0, -0.05};
		hiddenselections[] = {"rocket","pack"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\Z12\Rocket_co.paa","\y\knd\addons\jetpacks\tx\Z12\pack_co.paa"};
		knd_isRocketJetpack = 1;
	};
	class tae_jetpack_Z4 : tae_jetpack_centurios_base {
		displayName = "Z-4 Jetpack";
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		model = "\y\knd\addons\jetpacks\data\Z4.p3d";
		CJETPACK_nozzleOffsetLeft[] = {-0.10, 0, -0.10};
		CJETPACK_nozzleOffsetRight[] = {0.10, 0, -0.10};
		hiddenselections[] = {"rocket","pack"};
		hiddenselectionstextures[] = {"\y\knd\addons\jetpacks\tx\z4\rocket_co.paa","\y\knd\addons\jetpacks\tx\z4\pack_co.paa"};
		knd_isRocketJetpack = 1;
	};
	
	//Normal Backpacks
	class tgf_backpacks_modular_pack;
	class tgf_backpacks_modular_pack_female;
	class tgf_backpacks_modular_pack_lr;
	class tgf_backpacks_modular_pack_lr_female;
	class tgf_backpacks_modular_pack_engi;
	class tgf_backpacks_modular_pack_engi_female;
	
	
	class tae_modular_pack : tgf_backpacks_modular_pack {
		scope = 2;
		maximumload = 400;
		mass = 60;
	};
	class tae_modular_pack_at_aa: tae_modular_pack {
		scope = 1;
		scopeArsenal = 0;
		class TransportMagazines {
			class AT { magazine = "TAE_JMSLLTE_HH12_AT_Mag"; count = 3; };
			class AA { magazine = "TAE_JMSLLTE_HH12_AA_Mag"; count = 1; };
		};
	};
	class tae_modular_pack_grenadier : tae_modular_pack {
		scope = 1;
		scopeArsenal = 0;

		class TransportMagazines {
			class _xx_IDA_HE_LauncherGrenade {
				magazine = "IDA_HE_LauncherGrenade";
				count = 5;
			};
		};
	};
	class tae_modular_pack_heavy : tae_modular_pack {
		scope = 1;
		scopeArsenal = 0;
		class TransportMagazines {};
	};
	class tae_modular_pack_marksman : tae_modular_pack {
		scope = 1;
		scopeArsenal = 0;

		class TransportMagazines {
			class _xx_JLTS_DW32S_mag {
				magazine = "JLTS_DW32S_mag";
				count = 10;
			};
		};
	};
	class tae_modular_pack_medic : tae_modular_pack {
		scope = 1;
		scopeArsenal = 0;
		maximumload = 600;

		class TransportMagazines {
			class _xx_LFP_westarcarabine_Mag {
				magazine = "LFP_westarcarabine_Mag";
				count = 20;
			};
		};
	};
	class tae_modular_pack_female : tgf_backpacks_modular_pack_female {
		scope = 2;
		maximumload = 400;
		mass = 60;
	};
	class tae_modular_pack_lr : tgf_backpacks_modular_pack_lr {
		scope = 2;
		maximumload = 400;
		mass = 60;
		tf_dialog = "JLTS_clone_rto_radio_dialog";
		tf_dialogUpdate = "call TFAR_fnc_updateLRDialogToChannel;";
		tf_encryptionCode = "tf_independent_radio_code";
		tf_hasLRradio = 1;
		tf_range = 30000;
		tf_subtype = "digital_lr";
	};
	class tae_modular_pack_lr_female : tgf_backpacks_modular_pack_lr_female {
		scope = 2;
		maximumload = 400;
		mass = 60;
		tf_dialog = "JLTS_clone_rto_radio_dialog";
		tf_dialogUpdate = "call TFAR_fnc_updateLRDialogToChannel;";
		tf_encryptionCode = "tf_independent_radio_code";
		tf_hasLRradio = 1;
		tf_range = 30000;
		tf_subtype = "digital_lr";
	};
	class tae_modular_pack_engi : tgf_backpacks_modular_pack_engi {
		scope = 2;
		maximumload = 400;
		mass = 60;
	};
	class tae_modular_pack_engi_female : tgf_backpacks_modular_pack_engi_female {
		scope = 2;
		maximumload = 400;
		mass = 60;
	};
	
	// Custom Packs
	class tae_hondo_JT13 : tae_jetpack_JT13 {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Hondo's JT-13 Jetpack";
		descriptionShort = "Hondo's JT-13 Jetpack";
		hiddenselectionstextures[] = {"TAEGear\data\Hondo\JT13_Pack_Hondo_co.paa"};
	};
	class tae_hondo_JT13_LR : tae_jetpack_JT13_LR {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Hondo's JT-13 Jetpack LR";
		descriptionShort = "Hondo's JT-13 Jetpack LR";
		hiddenselectionstextures[] = {"TAEGear\data\Hondo\JT13_RTO_Pack_Hondo_co.paa"};
	};
	class tae_frenk_JT12 : tae_jetpack_JT12 {
		scope = 2;
		author = "House Kandosii and Jimothy";
		displayName = "Frenk's JT-12 Jetpack";
		descriptionShort = "Frenk's JT-12 Jetpack";
		hiddenSelectionsTextures[] = {
			"TAEGear\data\Frenk\JT12_Rocket_Frenk.paa",
			"TAEGear\data\Frenk\JT12_Pack_Frenk.paa"
		};
	};
	class tae_hades_JT12: tae_jetpack_JT12 {
		scope = 2;
		scopeArsenal = 2;
		scopeCurator = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Hades' JT-12 Jetpack";
		descriptionShort = "Hades' JT-12 Jetpack";
		hiddenSelectionsTextures[] = {
			"TAEGear\data\Hades\JT12_Rocket_Hades.paa",
			"TAEGear\data\Hades\JT12_Pack_Hades.paa"
		};
	};
	class tae_shen_JT12 : tae_jetpack_JT12 {
		scope = 2;
		scopeArsenal = 2;
		scopeCurator = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Shen's JT-12 Jetpack";
		descriptionShort = "Shen's JT-12 Jetpack";
		hiddenSelectionsTextures[] = {
			"TAEGear\data\Shen\JT12_Rocket_Shen_co.paa",
			"TAEGear\data\Shen\JT12_Pack_Shen_co.paa"
		};
	};
	class tae_shen_JT12_LR : tae_jetpack_JT12_LR {
		scope = 2;
		scopeArsenal = 2;
		scopeCurator = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Shen's JT-12 LR Jetpack";
		descriptionShort = "Shen's JT-12 LR Jetpack";
		hiddenSelectionsTextures[] = {
			"TAEGear\data\Shen\JT12_Rocket_Shen_co.paa",
			"TAEGear\data\Shen\JT12_RTO_Pack_Shen_co.paa"
		};
	};
	class tae_jimothy_JT12 : tae_jetpack_JT12 {
		scope = 2;
		author = "House Kandosii and Jimothy";
		displayName = "Jimothy's JT-12 Jetpack";
		descriptionShort = "Jimothy's JT-12 Jetpack";
		hiddenSelectionsTextures[] = {
			"TAEGear\data\Jimothy\JT12_Rocket_Jimothy.paa",
			"TAEGear\data\Jimothy\JT12_Pack_Jimothy.paa"
		};
	};
	class tae_andora_JT12 : tae_jetpack_JT12 {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Andora's JT-12 Jetpack";
		descriptionShort = "Andora's JT-12 Jetpack";
		hiddenSelectionsTextures[] = {
			"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa",
			"TAEGear\data\Andora\JT12_Pack_co.paa"
		};
	};
	class tae_andora_JT12_LR : tae_jetpack_JT12_LR {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Andora's JT-12 Jetpack LR";
		descriptionShort = "Andora's JT-12 Jetpack LR";
		hiddenSelectionsTextures[] = {
			"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa",
			"TAEGear\data\Andora\JT12_RTO_Pack_co.paa"
		};
	};
	class tae_stasik_JT12 : tae_jetpack_JT12 {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Stasik's JT-12 Jetpack";
		descriptionShort = "Stasik's JT-12 Jetpack";
		hiddenselectionstextures[] = {
			"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa",
			"TAEGear\data\Stasik\JT12_Pack_Stasik_co.paa"
		};
	};
	class tae_stasik_JT12_LR : tae_jetpack_JT12_LR {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Stasik's JT-12 Jetpack LR";
		descriptionShort = "Stasik's JT-12 Jetpack LR";
		hiddenselectionstextures[] = {
			"\y\knd\addons\jetpacks\tx\jt12\rocket_co.paa",
			"TAEGear\data\Stasik\JT12_RTO_Pack_Stasik_co.paa"
		};
	};
	class tae_edonn_JT13_LR : tae_jetpack_JT13_LR {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Edonn's JT-13 Jetpack LR";
		descriptionShort = "Edonn's JT-13 Jetpack LR";
		hiddenselectionstextures[] = {"TAEGear\data\Edonn\JT13_RTO_Pack_Edonn_co.paa"};
	};
	class tae_edonn_JT13 : tae_jetpack_JT13 {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Edonn's JT-13 Jetpack";
		descriptionShort = "Edonn's JT-13 Jetpack";
		hiddenselectionstextures[] = {"TAEGear\data\Edonn\JT13_Pack_Edonn_co.paa"};
	};
	class tae_nova_Z6 : tae_jetpack_Z6 {
		scope = 2;
		author = "Kandosii Mod Devs and Edonn";
		displayName = "Nova's Z-6 Jetpack";
		descriptionShort = "Nova's Z-6 Jetpack";
		hiddenselectionstextures[] = {
			"TAEGear\data\Nova\Z6_Rocket_Nova_co.paa",
			"TAEGear\data\Nova\Z6_Pack_Nova_co.paa"
		};
	};
};
