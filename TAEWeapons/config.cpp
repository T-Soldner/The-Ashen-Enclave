class CfgPatches {
	class TAEWeapons {
		name = "The Ashen Enclave AUX Mod";
		author = "TAE Mod Team";
		url = "https://discord.gg/9zgGp5QSW7";
		requiredVersion = 1.60;
		requiredAddons[] = { "IDA_INDEP", "mti_armoury_weapons_hpb", "3AS_Equipment", "mti_armoury_explosives_compat", "knd_amban",
			"3AS_Weapons", "IDA_Ammo", "IDA_Republic", "knd_gadgets_core",
			"JMSLLTE_w_launchers", "JMSLLTE_wep_mags", "mti_armoury_weapons_bowcaster" };
		units[] = {};
		weapons[] = {
			"tae_TargetingScope_FP2",
			"tae_IQA11a",
			"tae_Galaar90a",
			"tae_HPB14",
			"tae_Amban"
		};
		skipWhenMissingDependencies = 1;
	};
};

class CfgAmmo {
	class ammo_Penetrator_Titan_AT;
	class 3AS_ammo_Penetrator_MK41;
	class 3AS_Detonator_1RND;
	class TAE_3AS_Detonator_1RND: 3AS_Detonator_1RND {
		hit = 20;
		indirectHit = 12;
		indirectHitRange = 6;
	};

	class knd_wrist_round_unguided;
	class TAE_knd_wrist_round_unguided: knd_wrist_round_unguided {
		hit = 65;
		indirectHit = 15;
		indirectHitRange = 6;
	};

	class knd_wrist_round;
	class TAE_knd_wrist_round: knd_wrist_round {
		hit = 90;
		indirectHit = 12;
		indirectHitRange = 3;
	};

	class knd_ammo_z6Rocket_HEAT;
	class TAE_knd_ammo_z6Rocket_HEAT: knd_ammo_z6Rocket_HEAT {
		hit = 180;
		indirectHit = 35;
		indirectHitRange = 8;
		submunitionAmmo = "";
	};

	class TAE_knd_ammo_z6Rocket_AT_Penetrator: ammo_Penetrator_Titan_AT { hit = 450; };
	class knd_ammo_z6Rocket_AT;
	class TAE_knd_ammo_z6Rocket_AT: knd_ammo_z6Rocket_AT {
		hit = 250;
		indirectHit = 20;
		indirectHitRange = 3;
		submunitionAmmo = "TAE_knd_ammo_z6Rocket_AT_Penetrator";
	};

	class knd_ammo_z6rocket_AA;
	class TAE_knd_ammo_z6rocket_AA: knd_ammo_z6rocket_AA {
		hit = 300;
		indirectHit = 30;
		indirectHitRange = 6;
		submunitionAmmo = "";
	};

	class TAE_3AS_M_Mk40_AT_Penetrator: 3AS_ammo_Penetrator_MK41 { hit = 250; };
	class 3AS_M_Mk40_AT;
	class TAE_3AS_M_Mk40_AT: 3AS_M_Mk40_AT {
		hit = 175;
		indirectHit = 20;
		indirectHitRange = 3;
		submunitionAmmo = "TAE_3AS_M_Mk40_AT_Penetrator";
	};

	class TAE_JMSLLTE_HH12_AT_Penetrator: ammo_Penetrator_Titan_AT { hit = 850; };
	class JMSLLTE_HH12_AT;
	class TAE_JMSLLTE_HH12_AT: JMSLLTE_HH12_AT {
		hit = 800;
		indirectHit = 30;
		indirectHitRange = 4;
		submunitionAmmo = "TAE_JMSLLTE_HH12_AT_Penetrator";
	};

	class JMSLLTE_HH12_AA;
	class TAE_JMSLLTE_HH12_AA: JMSLLTE_HH12_AA {
		hit = 600;
		indirectHit = 50;
		indirectHitRange = 8;
	};

	class TAE_IDA_Missile_Blue_Penetrator: ammo_Penetrator_Titan_AT { hit = 700; };
	class IDA_Missile_Blue;
	class TAE_IDA_Missile_Blue: IDA_Missile_Blue {
		hit = 650;
		indirectHit = 40;
		indirectHitRange = 5;
		submunitionAmmo = "TAE_IDA_Missile_Blue_Penetrator";
	};

	class G_40mm_HE;
	class TAE_G_40mm_HE: G_40mm_HE {
		hit = 80;
		indirectHit = 15;
		indirectHitRange = 6;
	};

	class 3AS_MK54_HE;
	class TAE_3AS_MK54_HE: 3AS_MK54_HE {
		hit = 80;
		indirectHit = 15;
		indirectHitRange = 6;
	};

	class IDA_HE_LauncherGrenade;
	class TAE_IDA_HE_LauncherGrenade: IDA_HE_LauncherGrenade {
		hit = 80;
		indirectHit = 15;
		indirectHitRange = 6;
	};

	class IDA_RifleGrenade;
	class TAE_IDA_RifleGrenade: IDA_RifleGrenade {
		hit = 60;
		indirectHit = 12;
		indirectHitRange = 5;
	};

	class 3AS_MPL_25mm_HE;
	class TAE_3AS_MPL_25mm_HE: 3AS_MPL_25mm_HE {
		hit = 55;
		indirectHit = 10;
		indirectHitRange = 5;
	};

	class TAE_3AS_MPL_25mm_HEAT_Penetrator: ammo_Penetrator_Titan_AT { hit = 100; };
	class 3AS_MPL_25mm_HEAT;
	class TAE_3AS_MPL_25mm_HEAT: 3AS_MPL_25mm_HEAT {
		hit = 110;
		indirectHit = 6;
		indirectHitRange = 2;
		submunitionAmmo = "TAE_3AS_MPL_25mm_HEAT_Penetrator";
		submunitionDirectionType = "SubmunitionModelDirection";
		submunitionInitSpeed = 1000;
		submunitionParentSpeedCoef = 0;
		submunitionInitialOffset[] = {0,0,-0.2};
		triggerOnImpact = 1;
		deleteParentWhenTriggered = 0;
	};

	class mti_armoury_ammo_Bowcaster_Heavy;
	class TAE_mti_armoury_ammo_Bowcaster_Heavy: mti_armoury_ammo_Bowcaster_Heavy {
		hit = 55;
		indirectHit = 8;
		indirectHitRange = 4;
	};

	class 3AS_Detpack;
	class TAE_DetPack_Ammo: 3AS_Detpack {
		defaultMagazine = "TAE_DetPack";
		ace_explosives_magazine = "TAE_DetPack";
	};
	class mti_armoury_ammo_hpb_base;
	class mti_armoury_ammo_hpb_scatter;
	class mti_armoury_ammo_Shotgun_Sub_HP;

	class tae_ammo_HPB14 : mti_armoury_ammo_hpb_base {
		hit = 4.5;
		caliber = 2;
		indirectHit = 0;
		indirectHitRange = 0;
	};

	class tae_ammo_HPB14_scatter_pellet : mti_armoury_ammo_Shotgun_Sub_HP {
		hit = 3;
		caliber = 1;
		indirectHit = 0;
		indirectHitRange = 0;
	};

	class tae_ammo_HPB14_scatter : mti_armoury_ammo_hpb_scatter {
		hit = 3;
		caliber = 1;
		indirectHit = 0;
		indirectHitRange = 0;
		submunitionAmmo = "tae_ammo_HPB14_scatter_pellet";
	};
};

class CfgMagazineWells {
	class TAE_HH12 { TAE_Magazines[] = {"TAE_JMSLLTE_HH12_AT_Mag", "TAE_JMSLLTE_HH12_AA_Mag"}; };
	class TAE_PLX1 { TAE_Magazines[] = {"TAE_IDA_PLX1_Rocket"}; };
	class UGL_40x36 { TAE_Magazines[] = {"TAE_1Rnd_HE_Grenade_shell"}; };
	class 3UGL_40x36 { TAE_Magazines[] = {"TAE_3Rnd_HE_Grenade_shell"}; };
	class 3AS_MPL_MagWell { TAE_Magazines[] = {"TAE_3AS_3Rnd_HE_Grenade_shell", "TAE_3AS_3Rnd_HEAT_Grenade_shell"}; };
	class mti_armoury_magwell_bowcaster_heavy { TAE_Magazines[] = {"TAE_mti_armoury_mag_Bowcaster_Heavy_2"}; };
};

class CfgMagazines {
	// Fixed RPS-6 and 3AS/IDA GL magazines keep their original IDs.
	class 3AS_ThermalDetonator;
	class TAE_3AS_ThermalDetonator: 3AS_ThermalDetonator {
		ammo = "TAE_3AS_Detonator_1RND";
	};
	class CA_LauncherMagazine;
	class 3AS_MK40_AT_Guided: CA_LauncherMagazine {
		ammo = "TAE_3AS_M_Mk40_AT";
	};
	class JMSLLTE_HH12_AT_Mag;
	class TAE_JMSLLTE_HH12_AT_Mag: JMSLLTE_HH12_AT_Mag {
		ammo = "TAE_JMSLLTE_HH12_AT";
	};
	class JMSLLTE_HH12_AA_Mag;
	class TAE_JMSLLTE_HH12_AA_Mag: JMSLLTE_HH12_AA_Mag {
		ammo = "TAE_JMSLLTE_HH12_AA";
	};
	class IDA_PLX1_Rocket;
	class TAE_IDA_PLX1_Rocket: IDA_PLX1_Rocket {
		ammo = "TAE_IDA_Missile_Blue";
	};
	class 1Rnd_HE_Grenade_shell;
	class TAE_1Rnd_HE_Grenade_shell: 1Rnd_HE_Grenade_shell {
		ammo = "TAE_G_40mm_HE";
	};
	class 3Rnd_HE_Grenade_shell;
	class TAE_3Rnd_HE_Grenade_shell: 3Rnd_HE_Grenade_shell {
		ammo = "TAE_G_40mm_HE";
	};
	class CA_Magazine;
	class 3AS_3UGL_MK54_HE_shell: CA_Magazine {
		ammo = "TAE_3AS_MK54_HE";
	};
	class IDA_HE_LauncherGrenade: 1Rnd_HE_Grenade_shell {
		ammo = "TAE_IDA_HE_LauncherGrenade";
	};
	class IDA_HE_RifleGrenade: 1Rnd_HE_Grenade_shell {
		ammo = "TAE_IDA_RifleGrenade";
	};
	class 3AS_3Rnd_HE_Grenade_shell;
	class TAE_3AS_3Rnd_HE_Grenade_shell: 3AS_3Rnd_HE_Grenade_shell {
		ammo = "TAE_3AS_MPL_25mm_HE";
	};
	class 3AS_3Rnd_HEAT_Grenade_shell;
	class TAE_3AS_3Rnd_HEAT_Grenade_shell: 3AS_3Rnd_HEAT_Grenade_shell {
		ammo = "TAE_3AS_MPL_25mm_HEAT";
	};
	class mti_armoury_mag_Bowcaster_Heavy_2;
	class TAE_mti_armoury_mag_Bowcaster_Heavy_2: mti_armoury_mag_Bowcaster_Heavy_2 {
		ammo = "TAE_mti_armoury_ammo_Bowcaster_Heavy";
	};

	class knd_mag_amban;
	class tae_mag_Amban: knd_mag_amban {
		author = "House Kandosii";
		dlc = "The Ashen Enclave AUX Mod";
		displayName = "[TAE] Amban Energy Pack";
		mass = 12.5;
	};
	class SatchelCharge_Remote_Mag;
	class 3AS_DetPack: SatchelCharge_Remote_Mag {
		class ACE_Triggers;
	};
	class TAE_DetPack: 3AS_DetPack {
		scope = 2;
		scopeArsenal = 2;
		displayName = "[TAE] Detonator Pack";
		ammo = "TAE_DetPack_Ammo";
		class ACE_Triggers: ACE_Triggers {
			SupportedTriggers[] = {"Timer", "Command", "3AS_Transmitter", "mti_explosives_clacker"};
			class mti_explosives_clacker {
				FuseTime = 0.5;
			};
		};
	};
	class mti_armoury_mag_HPB;
	class mti_armoury_mag_hpb_underbarrel;

	class tae_mag_HPB14 : mti_armoury_mag_HPB {
		author = "TAE Mod Team";
		dlc = "The Ashen Enclave AUX Mod";
		displayName = "HPB-14 150rnd Reduced-Power Energy Cell";
		displayNameShort = "Reduced Power";
		descriptionShort = "Reduced-power energy cell for the TAE HPB-14";
		ammo = "tae_ammo_HPB14";
	};

	class tae_mag_HPB14_scatter : mti_armoury_mag_hpb_underbarrel {
		author = "TAE Mod Team";
		dlc = "The Ashen Enclave AUX Mod";
		displayName = "HPB-14 10rnd Reduced-Power Scatter Cell";
		displayNameShort = "Reduced-Power Scatter";
		descriptionShort = "Reduced-power scatter cell for the TAE HPB-14";
		ammo = "tae_ammo_HPB14_scatter";
	};
};

class CowsSlot;
class PointerSlot;

class CfgWeapons {
	class knd_wristrocket_unguided;
	class TAE_knd_wristrocket_unguided: knd_wristrocket_unguided {
		knd_WristWrocketAmmoType = "TAE_knd_wrist_round_unguided";
	};
	class knd_wristrocket;
	class TAE_knd_wristrocket: knd_wristrocket {
		knd_WristWrocketAmmoType = "TAE_knd_wrist_round";
	};
	class knd_z6rocket;
	class TAE_knd_z6rocket: knd_z6rocket {
		knd_JetpackAmmoType = "TAE_knd_ammo_z6Rocket_HEAT";
	};
	class knd_z6rocket_AT;
	class TAE_knd_z6rocket_AT: knd_z6rocket_AT {
		knd_JetpackAmmoType = "TAE_knd_ammo_z6Rocket_AT";
	};
	class knd_z6rocket_AA;
	class TAE_knd_z6rocket_AA: knd_z6rocket_AA {
		knd_JetpackAmmoType = "TAE_knd_ammo_z6rocket_AA";
	};

	class GrenadeLauncher;
	class Throw: GrenadeLauncher {
		class 3AS_Detonator;
		class TAE_Detonator: 3AS_Detonator {
			magazines[] = {"TAE_3AS_ThermalDetonator"};
		};
		muzzles[] += {"TAE_Detonator"};
	};

	class Launcher_Base_F;
	class JMSLLTE_HH12_launcher: Launcher_Base_F {
		magazineWell[] += {"TAE_HH12"};
	};
	class launch_B_Titan_Short_F;
	class IDA_PLX1: launch_B_Titan_Short_F {
		magazineWell[] += {"TAE_PLX1"};
	};

	class Default;
	class Put: Default {
		class PutMuzzle;
		class 3AS_DetPackMuzzle: PutMuzzle {
			magazines[] += {"TAE_DetPack"};
		};
	};
	class knd_amban_F;
	class knd_amban_old_F: knd_amban_F {
		class WeaponSlotsInfo;
	};
	class tae_Amban: knd_amban_old_F {
		author = "House Kandosii";
		dlc = "The Ashen Enclave AUX Mod";
		displayName = "[TAE] Amban Phase-Pulse Rifle";
		baseWeapon = "tae_Amban";
		scope = 2;
		scopeArsenal = 2;
		muzzles[] = {"this"};
		magazines[] = {"tae_mag_Amban"};
		magazineWell[] = {};
		delete knd_stunmuzzle;
		class WeaponSlotsInfo: WeaponSlotsInfo {
			class PointerSlot: PointerSlot {
				compatibleItems[] = {"mti_armoury_weapons_core_Flashlight_nomodel"};
			};
			// Replace the inherited bipod slot without inheriting its compatibility list.
			class UnderBarrelSlot {
				linkProxy = "";
				class compatibleItems {};
			};
		};
	};
	class InventoryOpticsItem_Base_F;
	class WeaponSlotsInfo;

	class IDA_TargetingScope;
	class IDA_IQA11;
	class arifle_MX_Base_F;
	class IDA_Galaar90: arifle_MX_Base_F {
		class WeaponSlotsInfo: WeaponSlotsInfo {
			class CowsSlot;
		};
	};
	class mti_armoury_weapon_hpb_base;
	class mti_armoury_weapon_hpb : mti_armoury_weapon_hpb_base {
		class Standard;
		class Heavy;
	};

	class tae_TargetingScope_FP2 : IDA_TargetingScope {
		scope = 2;
		scopeArsenal = 2;
		dlc = "The Ashen Enclave AUX Mod";
		author = "Edonn";
		displayName = "FP-2 Targeting Scope";

		class ItemInfo : InventoryOpticsItem_Base_F {
			mass = 10;
			optics = 1;
			modelOptics = "\A3\Weapons_F\acc\reticle_lrps_F";
			allowedSlots[] = {801,701,901};

			class OpticsModes {
				class IDA_TargetingScope {
					opticsID = 2;
					useModelOptics = 1;
					opticsPPEffects[] = {"OpticsRadialBlur1","OpticsBlur1"};
					opticsZoomMin = 0.0083;
					opticsZoomMax = 0.05;
					opticsZoomInit = 0.05;
					discreteDistance[] = {200};
					discreteDistanceInitIndex = 0;
					discreteInitIndex = 0;
					discretefov[] = {0.05,0.025,0.0167,0.0125,0.01,0.0083};
					distanceZoomMin = 100;
					distanceZoomMax = 1000;
					memoryPointCamera = "opticView";
					visionMode[] = {};
					opticsFlare = 1;
					opticsDisablePeripherialVision = 1;
					cameraDir = "";
				};
			};
		};
	};

	class tae_IQA11a : IDA_IQA11 {
		dlc = "The Ashen Enclave AUX Mod";
		author = "Edonn";
		scope = 2;
		scopeArsenal = 2;
		displayName = "IQA-11a Targeting Blaster";
		baseWeapon = "tae_IQA11a";

		class WeaponSlotsInfo : WeaponSlotsInfo {
			mass = 120;

			class CowsSlot : CowsSlot {
				compatibleItems[] = { "IDA_TargetingScope", "tae_TargetingScope_FP2" };
				iconPicture = "";
			};

			class MuzzleSlot;
			class PointerSlot;
			class UnderBarrelSlot;
		};

		class LinkedItems {
			class LinkedItemsOptic {
				slot = "CowsSlot";
				item = "tae_TargetingScope_FP2";
			};
		};
	};

	class tae_Galaar90a : IDA_Galaar90 {
		dlc = "The Ashen Enclave AUX Mod";
		author = "Edonn";
		scope = 2;
		scopeArsenal = 2;
		displayName = "Galaar-90a Targeting Blaster";
		baseWeapon = "tae_Galaar90a";

		class WeaponSlotsInfo : WeaponSlotsInfo {
			class CowsSlot : CowsSlot {
				compatibleItems[] = { "IDA_TargetingScope", "tae_TargetingScope_FP2" };
			};
		};

		class LinkedItems {
			class LinkedItemsOptic {
				slot = "CowsSlot";
				item = "tae_TargetingScope_FP2";
			};
		};
	};

	class tae_HPB14 : mti_armoury_weapon_hpb {
		author = "TAE Mod Team";
		dlc = "The Ashen Enclave AUX Mod";
		scope = 2;
		scopeArsenal = 2;
		displayName = "HPB-14 Heavy Blaster Rifle (Reduced Power)";
		baseWeapon = "tae_HPB14";
		muzzles[] = {"Standard"};
		magazines[] = {"tae_mag_HPB14"};
		magazineWell[] = {};

		class Standard : Standard {
			magazines[] = {"tae_mag_HPB14"};
			magazineWell[] = {};
		};

		class Heavy : Heavy {
			magazines[] = {"tae_mag_HPB14_scatter"};
			magazineWell[] = {};
		};
	};
};
