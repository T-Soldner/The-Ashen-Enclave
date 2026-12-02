class CfgPatches {
	class TAEWeapons {
		name = "The Ashen Enclave AUX Mod";
		author = "TAE Mod Team";
		url = "https://discord.gg/9zgGp5QSW7";
		requiredVersion = 1.60;
		requiredAddons[] = { "IDA_INDEP", "mti_armoury_weapons_hpb", "3AS_Equipment", "mti_armoury_explosives_compat", "knd_amban" };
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

class CfgMagazines {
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
