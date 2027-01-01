#define TAE_PATROL_RESUPPLY \
maximumLoad = 4000; \
class TransportWeapons { \
	class RPS6 { weapon = "3AS_RPS6_G"; count = 4; }; \
}; \
class TransportItems { \
	class TinVerySmall { name = "knd_crates_ammoTin_verySmall"; count = 25; }; \
	class TinSmall { name = "knd_crates_ammoTin_small"; count = 25; }; \
	class TinLarge { name = "knd_crates_ammoTin_large"; count = 25; }; \
	class Tourniquet { name = "ACE_tourniquet"; count = 20; }; \
	class Splint { name = "ACE_splint"; count = 15; }; \
	class Morphine { name = "ACE_morphine"; count = 15; }; \
	class Epinephrine { name = "ACE_epinephrine"; count = 15; }; \
	class Adenosine { name = "ACE_adenosine"; count = 10; }; \
	class Painkillers { name = "ACE_painkillers"; count = 15; }; \
	class Bacta1000 { name = "mti_armoury_props_medical_Bacta_Item_1000"; count = 10; }; \
	class Bacta500 { name = "mti_armoury_props_medical_Bacta_Item_500"; count = 15; }; \
	class Bacta250 { name = "mti_armoury_props_medical_Bacta_Item_250"; count = 15; }; \
	class SurgicalKit { name = "ACE_surgicalKit"; count = 2; }; \
	class AED { name = "adv_aceCPR_AED"; count = 2; }; \
	class Medisensor { name = "MTI_Medisensor"; count = 2; }; \
	class BactaSprayBox { name = "TAE_BactaSpray_Box"; count = 10; }; \
	class BactaPatchBox { name = "TAE_BactaPatch_Box"; count = 10; }; \
	class BactaPatch { name = "MTI_BactaPatch"; count = 15; }; \
	class BactaSpray { name = "MTI_BactaSpray"; count = 15; }; \
};

class CfgPatches {
	class TAEVehicles {
		name = "TAE Vehicles";
		author = "TAE Mod Team";
		requiredAddons[] = {
			"A3_Data_F_Loadorder",
			"3AS_Vwing",
			"3AS_Rebel_Heli_Aegis_C",
			"3AS_Rebel_Armor_PX10",
			"ace_cargo",
			"ace_missileguidance",
			"knd_astromechs",
			"knd_gadgets_core",
			"knd_vehicles_komrk",
			"knd_vehicles_skycat",
			"knd_vehicles_imperial",
			"JMSLLTE_vehgr_LIUV",
			"pkv5_vehicles",
			"pkv5_weapons",
			"TAEObjects",
			"TAEUnits_HouseKarr",
			"mti_armoury_vehicles_weapons",
			"mti_armoury_vehicles_delta",
			"mti_armoury_vehicles_barc",
			"mti_armoury_statics_stretcher",
			"ls_vehicles_z98",
			"knd_jdumb"
		};
		units[] = {
			"TAE_PKV5_Cannon",
			"TAE_PKV5_Multi",
			"TAE_PKV5_MLRS",
			"TAE_PKV5_Mortar",
			"TAE_PKV5_AA",
			"TAE_Acklay_LIU",
			"TAE_CPH_Speeder",
			"TAE_PX10_R3",
			"TAE_VWing",
			"TAE_Aegis_Carrier",
			"TAE_KomrkFighter_Transport",
			"TAE_Skycat_Transport",
			"TAE_Z98_Headhunter",
			"TAE_Delta7_Interceptor",
			"TAE_BARC_Stretcher"
		};
		weapons[] = {
			"TAE_BARC_Repeater",
			"TAE_weapon_AA_Cannon",
			"TAE_Z98_Heavy_Cannon",
			"TAE_Skycat_weapon_MPR10",
			"TAE_Skycat_weapon_Talon",
			"TAE_Skycat_weapon_Firebrand",
			"TAE_Skycat_weapon_Wraith",
			"TAE_Komrk_weapon_Lightning",
			"TAE_Komrk_weapon_Typhoon",
			"TAE_Komrk_weapon_Hurricane",
			"TAE_Komrk_weapon_Stalkers",
			"TAE_Komrk_weapon_Hammers",
			"TAE_Z98_weapon_Lightning",
			"TAE_Z98_weapon_Typhoon",
			"TAE_Z98_weapon_Hurricane",
			"TAE_Z98_weapon_Hammers",
			"TAE_Z98_weapon_Stalkers",
			"TAE_Z98_weapon_DB78"
		};
	};
};

class CfgEditorSubcategories {
	class TAE_EdSubcat_HouseKarr_Armored {
		displayName = "Armored";
	};
	class TAE_EdSubcat_HouseKarr_Speeders {
		displayName = "Speeders";
	};
	class TAE_EdSubcat_HouseKarr_Aircraft {
		displayName = "Aircraft";
	};
};

class CfgFunctions {
	class TAE {
		class Vehicles {
			file = "\TAEVehicles\functions";
			class initBarcStretcher { postInit = 1; };
		};
	};
};

class CfgWeapons {
	class CannonCore;
	class PKV5_Cannon_105mm_Laser;
	class PKV5_Autocannon_25mm_Laser;
	class TAE_PKV5_MultiAutocannon: PKV5_Autocannon_25mm_Laser {
		ace_overpressure_priority = 2;
		ace_overpressure_range = 0;
		ace_overpressure_damage = 0;
	};
	class PKV5_ConcussionATGM;
	class TAE_PKV5_MultiATGM: PKV5_ConcussionATGM {
		ace_overpressure_priority = 2;
		ace_overpressure_range = 0;
		ace_overpressure_damage = 0;
	};
	class PKV5_FlakCannon_35mm_Quad;
	class TAE_PKV5_AAFlak: PKV5_FlakCannon_35mm_Quad {
		ace_overpressure_priority = 2;
		ace_overpressure_range = 0;
		ace_overpressure_damage = 0;
	};
	class PKV5_AA_MissilePod;
	class TAE_PKV5_AAMissiles: PKV5_AA_MissilePod {
		ace_overpressure_priority = 2;
		ace_overpressure_range = 0;
		ace_overpressure_damage = 0;
	};
	class TAE_PKV5_MassDriver_105mm: PKV5_Cannon_105mm_Laser {
		// Select this weapon's zero values over inherited magazine or ammo values.
		ace_overpressure_priority = 2;
		ace_overpressure_range = 0;
		ace_overpressure_damage = 0;
	};
	class mti_armoury_weapon_Z95_Heavy_Cannon;
	class TAE_Z98_Heavy_Cannon: mti_armoury_weapon_Z95_Heavy_Cannon {
		// Permit vehicle use without changing the upstream cannon or its ballistics.
		scope = 1;
	};
	class mti_armoury_weapon_AA_Cannon;
	class TAE_weapon_AA_Cannon: mti_armoury_weapon_AA_Cannon {
		// Target lead and predicted impact indicators, without automatic aim adjustment.
		ballisticsComputer = 4 + 8;
	};
	class 3AS_BARC_Repeater: CannonCore {
		class manual;
		class close;
		class short;
		class medium;
		class far;
	};
	class TAE_BARC_Repeater: 3AS_BARC_Repeater {
		// Half the original 0.3-second interval; retain AI burst patterns.
		class manual: manual { reloadTime = 0.15; };
		class close: close { reloadTime = 0.15; };
		class short: short { reloadTime = 0.15; };
		class medium: medium { reloadTime = 0.15; };
		class far: far { reloadTime = 0.15; };
	};
	class mti_armoury_weapon_AA_Missile_Light_Pylon;
	class mti_armoury_weapon_AA_Short_Missile_Pylon;
	class mti_armoury_weapon_AA_Long_Missile_Pylon;
	class mti_armoury_weapon_AGM_Missile_Pylon;
	class mti_armoury_weapon_Harm_Missile_Pylon;
	class ace_missileguidance_dagr;
	class knd_pylonweapon_jdumb;

	class TAE_Skycat_weapon_MPR10: ace_missileguidance_dagr {
		displayName = "MPR-10 Guided Proton Rockets";
		displayNameShort = "MPR-10";
		magazines[] = {
			"TAE_Skycat_mag_MPR10"
		};
	};

	class TAE_Komrk_weapon_Hammers: mti_armoury_weapon_AGM_Missile_Pylon {
		displayName = "Firebrand Proton Missile";
		displayNameShort = "Firebrand";
		magazines[] = {
			"TAE_Komrk_mag_Hammers"
		};
	};

	class TAE_Komrk_weapon_Lightning: mti_armoury_weapon_AA_Missile_Light_Pylon {
		displayName = "Talon Interceptor";
		displayNameShort = "Talon";
		magazines[] = {
			"TAE_Komrk_mag_Lightning"
		};
	};

	class TAE_Komrk_weapon_Typhoon: mti_armoury_weapon_AA_Short_Missile_Pylon {
		displayName = "Pursuit Concussion Missile";
		displayNameShort = "Pursuit";
		magazines[] = {
			"TAE_Komrk_mag_Typhoon"
		};
	};

	class TAE_Komrk_weapon_Hurricane: mti_armoury_weapon_AA_Long_Missile_Pylon {
		displayName = "Longspear Missile";
		displayNameShort = "Longspear";
		magazines[] = {
			"TAE_Komrk_mag_Hurricane"
		};
	};

	class TAE_Komrk_weapon_Stalkers: mti_armoury_weapon_Harm_Missile_Pylon {
		displayName = "Wraith Anti-Radiation Missile";
		displayNameShort = "Wraith";
		magazines[] = {
			"TAE_Komrk_mag_Stalkers"
		};
	};

	class TAE_Skycat_weapon_Talon: TAE_Komrk_weapon_Lightning {
		magazines[] = {
			"TAE_Skycat_mag_Talon"
		};
	};

	class TAE_Skycat_weapon_Firebrand: TAE_Komrk_weapon_Hammers {
		magazines[] = {
			"TAE_Skycat_mag_Firebrand"
		};
	};

	class TAE_Skycat_weapon_Wraith: TAE_Komrk_weapon_Stalkers {
		magazines[] = {
			"TAE_Skycat_mag_Wraith"
		};
	};

	class TAE_Z98_weapon_Lightning: mti_armoury_weapon_AA_Missile_Light_Pylon {
		displayName = "Talon Interceptor";
		displayNameShort = "Talon";
		magazines[] = {
			"TAE_Z98_mag_Lightning"
		};
	};

	class TAE_Z98_weapon_Typhoon: mti_armoury_weapon_AA_Short_Missile_Pylon {
		displayName = "Pursuit Concussion Missile";
		displayNameShort = "Pursuit";
		magazines[] = {
			"TAE_Z98_mag_Typhoon"
		};
	};

	class TAE_Z98_weapon_Hurricane: mti_armoury_weapon_AA_Long_Missile_Pylon {
		displayName = "Longspear Missile";
		displayNameShort = "Longspear";
		magazines[] = {
			"TAE_Z98_mag_Hurricane"
		};
	};

	class TAE_Z98_weapon_Hammers: mti_armoury_weapon_AGM_Missile_Pylon {
		displayName = "Firebrand Proton Missile";
		displayNameShort = "Firebrand";
		magazines[] = {
			"TAE_Z98_mag_Hammers"
		};
	};

	class TAE_Z98_weapon_Stalkers: mti_armoury_weapon_Harm_Missile_Pylon {
		displayName = "Wraith Anti-Radiation Missile";
		displayNameShort = "Wraith";
		magazines[] = {
			"TAE_Z98_mag_Stalkers"
		};
	};

	class TAE_Z98_weapon_DB78: knd_pylonweapon_jdumb {
		displayName = "DB-78 Seismic Bomb";
		displayNameShort = "Seismic Bomb";
		magazines[] = {
			"TAE_Z98_mag_DB78"
		};
	};
};
class SensorTemplateActiveRadar;
class SensorTemplateDataLink;
class CfgAmmo {
	class mti_armoury_ammo_AA_Base_Ammo;
	class mti_armoury_ammo_AA_Ammo_Light: mti_armoury_ammo_AA_Base_Ammo {
		class Components {
			class SensorsManagerComponent {
				class Components {
					class IRSensorComponent;
				};
			};
		};
	};
	class TAE_ammo_Talon: mti_armoury_ammo_AA_Ammo_Light {
		maxSpeed = 700;
		maneuvrability = 40;
		missileLockMaxDistance = 1500;
		weaponLockSystem = 2 + 8;
		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						class AirTarget {
							minRange = 15000;
							maxRange = 15000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						angleRangeHorizontal = 150;
						angleRangeVertical = 150;
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minSpeedThreshold = 0;
						maxSpeedThreshold = 0;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
					class IRSensorComponent: IRSensorComponent {
						// 10x sensitivity compensates for low IR signatures; lock distance stays capped.
						class AirTarget {
							minRange = 15000;
							maxRange = 15000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
				};
			};
		};
	};
	class mti_armoury_ammo_AA_Ammo_Short: mti_armoury_ammo_AA_Base_Ammo {
		class Components {
			class SensorsManagerComponent {
				class Components {
					class IRSensorComponent;
				};
			};
		};
	};
	class TAE_ammo_Pursuit: mti_armoury_ammo_AA_Ammo_Short {
		thrust = 600;
		missileLockMaxDistance = 6000;
		weaponLockSystem = 2 + 8;
		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						class AirTarget {
							minRange = 60000;
							maxRange = 60000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						angleRangeHorizontal = 150;
						angleRangeVertical = 150;
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minSpeedThreshold = 0;
						maxSpeedThreshold = 0;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
					class IRSensorComponent: IRSensorComponent {
						// 10x sensitivity compensates for low IR signatures; lock distance stays capped.
						class AirTarget {
							minRange = 60000;
							maxRange = 60000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
				};
			};
		};
	};
	class mti_armoury_ammo_AA_Missile_Long: mti_armoury_ammo_AA_Base_Ammo {
		class Components {
			class SensorsManagerComponent {
				class Components {
					class IRSensorComponent;
				};
			};
		};
	};
	class TAE_ammo_Longspear: mti_armoury_ammo_AA_Missile_Long {
		maneuvrability = 15;
		maxSpeed = 2222.222222; // 8000 km/h
		missileLockMaxDistance = 12000;
		weaponLockSystem = 2 + 8;
		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						class AirTarget {
							minRange = 120000;
							maxRange = 120000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						angleRangeHorizontal = 190;
						angleRangeVertical = 190;
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minSpeedThreshold = 0;
						maxSpeedThreshold = 0;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
					class IRSensorComponent: IRSensorComponent {
						// 10x sensitivity compensates for low IR signatures; lock distance stays capped.
						class AirTarget {
							minRange = 120000;
							maxRange = 120000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {};
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minTrackableATL = -1000000;
						maxTrackableATL = 1000000;
					};
				};
			};
		};
	};
	class ACE_Hydra70_DAGR;
	class mti_armoury_ammo_AGM_Missile;

	class TAE_Skycat_ammo_MPR10: ACE_Hydra70_DAGR {
		displayName = "MPR-10 Guided Proton Rocket";
		displayNameShort = "MPR-10";
	};

	class TAE_Firebrand_ammo_IRLaser: mti_armoury_ammo_AGM_Missile {
		missileLockMaxDistance = 5000;
	};

	class TAE_Z98_ammo_Hammers: mti_armoury_ammo_AGM_Missile {
		irLock = 1;
		laserLock = 0;
		airLock = 0;
		nvLock = 1;
		weaponLockSystem = 2 + 16;

		missileLockCone = 90;
		missileKeepLockedCone = 120;
		missileLockMaxDistance = 5000;
		missileLockMinDistance = 100;
	};
};

class CfgMagazines {
	class mti_armoury_mag_AA_Light_Mag;
	class mti_armoury_mag_AA_Short_Mag;
	class mti_armoury_mag_AA_Long_Mag;
	class mti_armoury_mag_AGM_Mag;
	class mti_armoury_mag_HARM_Missile_Mag;
	class PylonRack_24Rnd_ACE_DAGR;
	class knd_pylonrack_jdumb;

	class TAE_Skycat_mag_MPR10: PylonRack_24Rnd_ACE_DAGR {
		displayName = "MPR-10 Guided Proton Rockets";
		displayNameShort = "MPR-10";
		descriptionShort = "Ten guided proton rockets for precision attacks against vehicles and hardened ground targets.";
		ammo = "TAE_Skycat_ammo_MPR10";
		count = 10;
		hardpoints[] = {
			"TAE_SKYCAT_HP_MPR10"
		};
		pylonWeapon = "TAE_Skycat_weapon_MPR10";
	};

	class TAE_Komrk_mag_Hammers: mti_armoury_mag_AGM_Mag {
		displayName = "Firebrand Proton Missile";
		displayNameShort = "Firebrand";
		descriptionShort = "Firebrand is an infrared- and laser-guided proton missile for air-to-ground strikes, with a maximum lock range of 5 kilometers.";
		ammo = "TAE_Firebrand_ammo_IRLaser";
		count = 3;
		hardpoints[] = {
			"TAE_KOMRK_HP_HAMMERS"
		};
		pylonWeapon = "TAE_Komrk_weapon_Hammers";
	};

	class TAE_Komrk_mag_Lightning: mti_armoury_mag_AA_Light_Mag {
		ammo = "TAE_ammo_Talon";
		displayName = "Talon Interceptor";
		displayNameShort = "Talon";
		descriptionShort = "Talon is a short-range anti-air interceptor missile with a maximum lock range of 1.5 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_KOMRK_HP_AA"
		};
		pylonWeapon = "TAE_Komrk_weapon_Lightning";
	};

	class TAE_Komrk_mag_Typhoon: mti_armoury_mag_AA_Short_Mag {
		ammo = "TAE_ammo_Pursuit";
		displayName = "Pursuit Concussion";
		displayNameShort = "Pursuit";
		descriptionShort = "Pursuit is a medium-range concussion missile for general anti-air engagements, with a maximum lock range of 6 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_KOMRK_HP_AA"
		};
		pylonWeapon = "TAE_Komrk_weapon_Typhoon";
	};

	class TAE_Komrk_mag_Hurricane: mti_armoury_mag_AA_Long_Mag {
		ammo = "TAE_ammo_Longspear";
		displayName = "Longspear";
		displayNameShort = "Longspear";
		descriptionShort = "Longspear is a long-range anti-air missile with a maximum lock range of 12 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_KOMRK_HP_AA"
		};
		pylonWeapon = "TAE_Komrk_weapon_Hurricane";
	};

	class TAE_Komrk_mag_Stalkers: mti_armoury_mag_HARM_Missile_Mag {
		displayName = "Wraith Anti-Radiation";
		displayNameShort = "Wraith";
		descriptionShort = "Wraith is an anti-radiation missile designed to engage active emitters.";
		count = 3;
		hardpoints[] = {
			"TAE_KOMRK_HP_STALKERS"
		};
		pylonWeapon = "TAE_Komrk_weapon_Stalkers";
	};

	class TAE_Skycat_mag_Talon: TAE_Komrk_mag_Lightning {
		hardpoints[] = {
			"TAE_SKYCAT_HP_TALON"
		};
		pylonWeapon = "TAE_Skycat_weapon_Talon";
	};

	class TAE_Skycat_mag_Firebrand: TAE_Komrk_mag_Hammers {
		hardpoints[] = {
			"TAE_SKYCAT_HP_FIREBRAND"
		};
		pylonWeapon = "TAE_Skycat_weapon_Firebrand";
	};

	class TAE_Skycat_mag_Wraith: TAE_Komrk_mag_Stalkers {
		hardpoints[] = {
			"TAE_SKYCAT_HP_WRAITH"
		};
		pylonWeapon = "TAE_Skycat_weapon_Wraith";
	};

	class TAE_Z98_mag_Lightning: mti_armoury_mag_AA_Light_Mag {
		ammo = "TAE_ammo_Talon";
		displayName = "Talon Interceptor";
		displayNameShort = "Talon";
		descriptionShort = "Talon is a short-range anti-air interceptor missile with a maximum lock range of 1.5 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_Z98_HP_OUTER_AA"
		};
		pylonWeapon = "TAE_Z98_weapon_Lightning";
	};

	class TAE_Z98_mag_Typhoon: mti_armoury_mag_AA_Short_Mag {
		ammo = "TAE_ammo_Pursuit";
		displayName = "Pursuit Concussion";
		displayNameShort = "Pursuit";
		descriptionShort = "Pursuit is a medium-range concussion missile for general anti-air engagements, with a maximum lock range of 6 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_Z98_HP_OUTER_AA",
			"TAE_Z98_HP_MIDDLE"
		};
		pylonWeapon = "TAE_Z98_weapon_Typhoon";
	};

	class TAE_Z98_mag_Hurricane: mti_armoury_mag_AA_Long_Mag {
		ammo = "TAE_ammo_Longspear";
		displayName = "Longspear";
		displayNameShort = "Longspear";
		descriptionShort = "Longspear is a long-range anti-air missile with a maximum lock range of 12 kilometers.";
		count = 3;
		hardpoints[] = {
			"TAE_Z98_HP_MIDDLE",
			"TAE_Z98_HP_INNER"
		};
		pylonWeapon = "TAE_Z98_weapon_Hurricane";
	};

	class TAE_Z98_mag_Hammers: mti_armoury_mag_AGM_Mag {
		displayName = "Firebrand Proton Missile";
		displayNameShort = "Firebrand";
		descriptionShort = "Firebrand is an infrared- and visual-guided proton missile for air-to-ground strikes, with a maximum lock range of 5 kilometers.";
		ammo = "TAE_Z98_ammo_Hammers";
		count = 3;
		hardpoints[] = {
			"TAE_Z98_HP_MIDDLE",
			"TAE_Z98_HP_INNER"
		};
		pylonWeapon = "TAE_Z98_weapon_Hammers";
	};

	class TAE_Z98_mag_Stalkers: mti_armoury_mag_HARM_Missile_Mag {
		displayName = "Wraith Anti-Radiation";
		displayNameShort = "Wraith";
		descriptionShort = "Wraith is an anti-radiation missile designed to engage active emitters.";
		count = 3;
		hardpoints[] = {
			"TAE_Z98_HP_INNER"
		};
		pylonWeapon = "TAE_Z98_weapon_Stalkers";
	};

	class TAE_Z98_mag_DB78: knd_pylonrack_jdumb {
		displayName = "DB-78 Seismic Bomb";
		displayNameShort = "Seismic Bomb";
		hardpoints[] = {
			"TAE_Z98_HP_INNER"
		};
		pylonWeapon = "TAE_Z98_weapon_DB78";
	};
};

class DefaultVehicleSystemsDisplayManagerLeft;
class DefaultVehicleSystemsDisplayManagerRight;

class CfgVehicles {
	class 3AS_Aegis_Carrier_F;
	class TAE_Aegis_Carrier: 3AS_Aegis_Carrier_F {
		scope = 2;
		scopeCurator = 2;
		displayName = "Aegis/C Carrier";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";
		side = 2;
		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {"TAE_Unit_Pilot"};
		hiddenSelectionsTextures[] = {
			"\TAEVehicles\data\aegis\house_karr_exterior_co.paa",
			"\3as\3as_rebel_heli\aegis_c\data\camo_aegis_c_interior_co.paa"
		};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {
					"\TAEVehicles\data\aegis\house_karr_exterior_co.paa",
					"\3as\3as_rebel_heli\aegis_c\data\camo_aegis_c_interior_co.paa"
				};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
		class Library {
			libTextDesc = "House Karr vehicle transport.";
		};
		class VehicleTransport {
			class Carrier {
				cargoBayDimensions[] = {"Limit1", "limit2"};
				disableHeightLimit = 1;
				maxLoadMass = 200000;
				cargoAlignment[] = {"center", "front"};
				cargoSpacing[] = {0, 0.15, 0};
				exits[] = {{0.00175714, -5, -1.9756}};
				unloadingInterval = 2;
				loadingDistance = 10;
				loadingAngle = 60;
				parachuteClassDefault = "B_Parachute_02_F";
				parachuteHeightLimitDefault = 50;
			};
		};
	};

	class Tank;
	class Tank_F: Tank {
		class Turrets {
			class MainTurret;
		};
	};
	class MBT_01_base_F: Tank_F {};
	class PKV5_MMTS_Base_F: MBT_01_base_F {};
	class PKV5_MMTS_Cannon_base_F: PKV5_MMTS_Base_F {};
	class B_PKV5_MMTS_Cannon_F: PKV5_MMTS_Cannon_base_F {
		class Turrets: Turrets {
			class MainTurret: MainTurret {};
		};
	};
	class TAE_PKV5_Cannon: B_PKV5_MMTS_Cannon_F {
		scope = 2;
		scopeCurator = 2;
		displayName = "PK-V5/B (Mass Driver)";
		author = "Kharak and Hataaylir";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_cannon_co.paa"};
		class Turrets: Turrets {
			class MainTurret: MainTurret {
				weapons[] = {"TAE_PKV5_MassDriver_105mm", "Laserdesignator_mounted", "SmokeLauncher"};
			};
		};
		hiddenSelectionsMaterials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_cannon.rvmat"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_cannon_co.paa"};
				materials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_cannon.rvmat"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class PKV5_MMTS_Multi_base_F: PKV5_MMTS_Base_F {};
	class B_PKV5_MMTS_Multi_F: PKV5_MMTS_Multi_base_F {
		class Turrets: Turrets {
			class MainTurret: MainTurret {};
		};
	};
	class TAE_PKV5_Multi: B_PKV5_MMTS_Multi_F {
		class Turrets: Turrets {
			class MainTurret: MainTurret {
				weapons[] = {"TAE_PKV5_MultiAutocannon", "TAE_PKV5_MultiATGM", "Laserdesignator_mounted", "SmokeLauncher"};
			};
		};
		scope = 2;
		scopeCurator = 2;
		displayName = "PK-V5/M (Multi-Purpose)";
		author = "Kharak and Hataaylir";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_multi_co.paa"};
		hiddenSelectionsMaterials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_multi.rvmat"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_multi_co.paa"};
				materials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_multi.rvmat"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class B_PKV5_MMTS_MLRS_F;
	class TAE_PKV5_MLRS: B_PKV5_MMTS_MLRS_F {
		scope = 2;
		scopeCurator = 2;
		displayName = "PK-V5/R (MLRS)";
		author = "Kharak and Hataaylir";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_mlrs_co.paa"};
		hiddenSelectionsMaterials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_mlrs.rvmat"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_mlrs_co.paa"};
				materials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_mlrs.rvmat"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class B_PKV5_MMTS_Mortar_F;
	class TAE_PKV5_Mortar: B_PKV5_MMTS_Mortar_F {
		scope = 2;
		scopeCurator = 2;
		displayName = "PK-V5/S (Siege Mortar)";
		author = "Kharak and Hataaylir";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_mortar_co.paa"};
		hiddenSelectionsMaterials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_mortar.rvmat"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_mortar_co.paa"};
				materials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_mortar.rvmat"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class PKV5_MMTS_AA_base_F: PKV5_MMTS_Base_F {};
	class B_PKV5_MMTS_AA_F: PKV5_MMTS_AA_base_F {
		class Turrets: Turrets {
			class MainTurret: MainTurret {};
		};
	};
	class TAE_PKV5_AA: B_PKV5_MMTS_AA_F {
		class Turrets: Turrets {
			class MainTurret: MainTurret {
				weapons[] = {"TAE_PKV5_AAFlak", "TAE_PKV5_AAMissiles", "Laserdesignator_mounted", "SmokeLauncher"};
			};
		};
		scope = 2;
		scopeCurator = 2;
		displayName = "PK-V5/A (Anti-Air)";
		author = "Kharak and Hataaylir";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_aa_co.paa"};
		hiddenSelectionsMaterials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_aa.rvmat"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				textures[] = {"\TAEVehicles\data\pkv5\chassis_co.paa", "\TAEVehicles\data\pkv5\turret_aa_co.paa"};
				materials[] = {"\z\pkv5\addons\vehicles\data\republic_nologo\chassis.rvmat", "\z\pkv5\addons\vehicles\data\republic_nologo\turret_aa.rvmat"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class JMSLLTE_B_veh_LIUSt_imp_F;
	class TAE_Acklay_LIU: JMSLLTE_B_veh_LIUSt_imp_F {
		scope = 2;
		scopeCurator = 2;
		displayName = "Acklay LIU";
		author = "JMax (original vehicle), Jimothy (Acklay textures)";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Speeders";
		side = 2;
		crew = "TAE_Unit_Veteran";
		typicalCargo[] = {"TAE_Unit_Veteran"};
		TAE_PATROL_RESUPPLY
		hiddenSelectionsTextures[] = {
			"\TAEVehicles\data\liu\acklay_hull_grey_co.paa",
			"\TAEVehicles\data\liu\acklay_int_grey_co.paa"
		};
		textureList[] = {"TAE_Acklay", 1};
		class TextureSources {
			class TAE_Acklay {
				displayName = "Acklay";
				author = "Jimothy";
				factions[] = {"TAE_Faction_HouseKarr"};
				textures[] = {
					"\TAEVehicles\data\liu\acklay_hull_grey_co.paa",
					"\TAEVehicles\data\liu\acklay_int_grey_co.paa"
				};
			};
		};
	};
	class Car_F;
	class knd_vehicles_imperial_cph: Car_F {
		class PlayerSteeringCoefficients;
	};
	class TAE_CPH_Speeder: knd_vehicles_imperial_cph {
		scope = 2;
		scopeCurator = 2;
		displayName = "C-PH Patrol Speeder Bike";
		// Increase low-speed steering angle; compensate the 100 km/h limit below.
		turnCoef = 3;
		enginePower = 632.5;
		peakTorque = 2599;
		maxSpeed = 200;
		class PlayerSteeringCoefficients: PlayerSteeringCoefficients {
			turnIncreaseConst = 2.5;
			turnIncreaseLinear = 1;
			maxTurnHundred = 5;
		};
		author = "Jenna and House Kandosii";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Speeders";
		side = 2;
		crew = "TAE_Unit_Veteran";
		typicalCargo[] = {"TAE_Unit_Veteran"};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\cph\camo1_co.paa"};
		textureList[] = {"HouseKarr", 1};
		class TextureSources {
			class HouseKarr {
				displayName = "House Karr";
				author = "Jenna and House Kandosii";
				textures[] = {"\TAEVehicles\data\cph\camo1_co.paa"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class 3AS_PX10_F;
	class 3AS_PX10_IMP_F: 3AS_PX10_F {
		class AnimationSources;
	};
	class 3AS_PX10_IMP_R3: 3AS_PX10_IMP_F {
		class AnimationSources: AnimationSources {
			class HideAttachmentDozer;
			class HideAttachmentFuel;
			class HideAttachmentPlate;
			class HideAttachmentRepair;
		};
	};
	class TAE_PX10_R3: 3AS_PX10_IMP_R3 {
		scope = 2;
		scopeCurator = 2;
		displayName = "Rook PX-10 CAV";
		author = "3AS Studio and Edonn";
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Armored";
		side = 2;
		crew = "TAE_Unit_Engineer";
		typicalCargo[] = {"TAE_Unit_Engineer"};
		TAE_PATROL_RESUPPLY
		hiddenSelectionsTextures[] = {
			"\TAEVehicles\data\px10\px10cav_imp_co.paa",
			"\TAEVehicles\data\px10\px10cavintback_co.paa",
			"\TAEVehicles\data\px10\px10cavintfront_co.paa",
			"\TAEVehicles\data\px10\px10fuel_imp_co.paa",
			"\TAEVehicles\data\px10\px10crane_co.paa"
		};
		textureList[] = {"HouseKarr", 1};
		class TextureSources {
			class HouseKarr {
				displayName = "Clan Rook";
				author = "3AS Studio and Edonn";
				textures[] = {
					"\TAEVehicles\data\px10\px10cav_imp_co.paa",
					"\TAEVehicles\data\px10\px10cavintback_co.paa",
					"\TAEVehicles\data\px10\px10cavintfront_co.paa",
					"\TAEVehicles\data\px10\px10fuel_imp_co.paa",
					"\TAEVehicles\data\px10\px10crane_co.paa"
				};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
		animationList[] = {"HideAttachmentDozer",0,"HideAttachmentFuel",0,"HideAttachmentPlate",0,"HideAttachmentRepair",0};
		class AnimationSources: AnimationSources {
			class HideAttachmentDozer: HideAttachmentDozer { displayName = ""; initPhase = 0; };
			class HideAttachmentFuel: HideAttachmentFuel { displayName = ""; initPhase = 0; };
			class HideAttachmentPlate: HideAttachmentPlate { displayName = ""; initPhase = 0; };
			class HideAttachmentRepair: HideAttachmentRepair { displayName = ""; initPhase = 0; };
		};
	};
	class Plane_Base_F;
	class Plane_Fighter_03_base_F: Plane_Base_F {
		class Components;
	};
	class 3AS_Vwing_base: Plane_Fighter_03_base_F {
		class Components: Components {
			class SensorsManagerComponent {
				class Components {
					class ActiveRadarSensorComponent;
				};
			};
		};
	};
	class TAE_VWing: 3AS_Vwing_base {
		reportRemoteTargets = 1;
		receiveRemoteTargets = 1;
		reportOwnPosition = 1;
		ace_cargo_hasCargo = 0;
		ace_cargo_space = 0;
		maximumLoad = 0;
		class TransportItems {};
		class TransportWeapons {};
		class TransportMagazines {};
		class TransportBackpacks {};
		class ACE_Cargo { class Cargo {}; };
		// Keep the pilot's countermeasures last, as on the Delta-7 and Z-98.
		weapons[] = {"mti_armoury_weapon_AA_Cannon", "Laserdesignator_pilotCamera", "ls_weapon_CMFlareLauncher"};
		magazines[] = {
			"mti_armoury_mag_AA_Cannon_Mag",
			"mti_armoury_mag_AA_Cannon_Mag",
			"Laserbatteries",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple"
		};
		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class DataLinkSensorComponent: SensorTemplateDataLink {};
					class ActiveRadarSensorComponent: ActiveRadarSensorComponent {
						angleRangeHorizontal = 360;
						angleRangeVertical = 360;
					};
				};
			};
			class TransportPylonsComponent {
				UIPicture = "3as\3as_z95\data\plane_z95_pylon_ca.paa";
				class pylons {
					class pylons1 {
						hardpoints[] = {"TAE_KOMRK_HP_AA"};
						attachment = "TAE_Komrk_mag_Typhoon";
						maxWeight = 5000;
						priority = 10;
						turret[] = {};
						UIposition[] = {0.6,0.45};
					};
					class pylons2: pylons1 { UIposition[] = {0.05,0.45}; mirroredMissilePos = 1; };
					class pylons3: pylons1 {
						hardpoints[] = {"TAE_KOMRK_HP_HAMMERS", "mti_armoury_weapon_Bomb_Pylon"};
						attachment = "TAE_Komrk_mag_Hammers";
						UIposition[] = {0.55,0.35};
					};
					class pylons4: pylons3 { UIposition[] = {0.1,0.35}; mirroredMissilePos = 3; };
					class pylons5: pylons3 {
						attachment = "mti_armoury_mag_Smart_Bomb_Mag_Light";
						UIposition[] = {0.5,0.25};
					};
					class pylons6: pylons5 { UIposition[] = {0.15,0.25}; mirroredMissilePos = 5; };
				};
				class presets {
					class Empty { displayName = "Empty"; attachment[] = {}; };
					class Default {
						displayName = "Mixed";
						attachment[] = {"TAE_Komrk_mag_Typhoon", "TAE_Komrk_mag_Typhoon", "TAE_Komrk_mag_Hammers", "TAE_Komrk_mag_Hammers", "mti_armoury_mag_Smart_Bomb_Mag_Light", "mti_armoury_mag_Smart_Bomb_Mag_Light"};
					};
				};
			};
		};
		// Match the airbrakes inherited by TAE's Delta-7 from MTI.
		airBrake = 55;
		airBrakeFrictionCoef = 60;
		scope = 2;
		scopeCurator = 2;
		displayName = "V-wing ""Ashen Viper""";
		displayNameShort = "V-wing ""Ashen Viper""";
		author = "3rd Army Studios, MokTech Industries and Edonn";
		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";
		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {"TAE_Unit_Pilot"};
		hiddenSelectionsTextures[] = {
			"\TAEVehicles\data\vwing\vwing_main_co.paa",
			"\TAEVehicles\data\vwing\vwing_astromechdroid_co.paa",
			"\TAEVehicles\data\vwing\vwing_wings_co.paa"
		};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "Ashen Viper";
				author = "3rd Army Studios and Edonn";
				textures[] = {
					"\TAEVehicles\data\vwing\vwing_main_co.paa",
					"\TAEVehicles\data\vwing\vwing_astromechdroid_co.paa",
					"\TAEVehicles\data\vwing\vwing_wings_co.paa"
				};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
		};
	};
	class BARC_Base;
	class 3AS_BARC_Base: BARC_Base {
		class Sounds;
		class Wheels {
			class LF;
			class LR;
			class RF;
			class RR;
		};
		class PlayerSteeringCoefficients;
	};
	class 3AS_Barc_501: 3AS_BARC_Base {};
	class 3AS_Barc: 3AS_Barc_501 {};
	class mti_armoury_vehicles_barc_base: 3AS_Barc {};
	class mti_armoury_vehicles_barc_stretcher: mti_armoury_vehicles_barc_base {
		class ACE_Actions {
			class ACE_MainActions {
				class mti_armoury_vehicles_barc_deployStretcher;
				class mti_armoury_vehicles_barc_stowStretcher;
			};
		};
		class Sounds: Sounds {};
		class Wheels: Wheels {
			class LF: LF {};
			class LR: LR {};
			class RF: RF {};
			class RR: RR {};
		};
		class PlayerSteeringCoefficients: PlayerSteeringCoefficients {};
	};
	class TAE_BARC_Stretcher: mti_armoury_vehicles_barc_stretcher {
		class ACE_Actions: ACE_Actions {
			class ACE_MainActions: ACE_MainActions {
				class mti_armoury_vehicles_barc_deployStretcher: mti_armoury_vehicles_barc_deployStretcher {
					statement = "['TAE_barcStretcherRequest', [_target, _player, true]] call CBA_fnc_serverEvent";
				};
				class mti_armoury_vehicles_barc_stowStretcher: mti_armoury_vehicles_barc_stowStretcher {
					condition = "private _stretcher = _target getVariable ['mti_armoury_vehicles_barc_stretcher', objNull]; alive _stretcher && {crew _stretcher isEqualTo []}";
					statement = "['TAE_barcStretcherRequest', [_target, _player, false]] call CBA_fnc_serverEvent";
				};
			};
		};
		scope = 2;
		scopeCurator = 2;
		displayName = "BARC Speeder";
		maxSpeed = 160;
		class Sounds: Sounds {
			// Upstream high-RPM layers have empty samples. Crossfade in a
			// real BARC loop as the existing low-RPM layer fades out.
			class TAE_EngineHigh_ext {
				sound[] = {"3AS\3AS_LightVics\3AS_BARC\sounds\eng_barcspeeder_hi.ogg", 0.65, 1, 300};
				frequency = "0.9 + (rpm factor[1600,3500])*0.25";
				volume = "engineOn*camPos*(rpm factor[1600,2040])";
			};
			class TAE_EngineHigh_int {
				sound[] = {"3AS\3AS_LightVics\3AS_BARC\sounds\eng_barcspeeder_hi.ogg", 1, 1};
				frequency = "0.9 + (rpm factor[1600,3500])*0.25";
				volume = "engineOn*(1-camPos)*(rpm factor[1600,2040])";
			};
		};
		hiddenSelectionsTextures[] = {"\TAEVehicles\data\barc\barc_house_karr_co.paa"};
		textureList[] = {"TAE_HouseKarr", 1};
		class TextureSources {
			class TAE_HouseKarr {
				displayName = "House Karr";
				author = "3rd Army Studios and Edonn";
				textures[] = {"\TAEVehicles\data\barc\barc_house_karr_co.paa"};
				factions[] = {"TAE_Faction_HouseKarr"};
			};
			class SOB {
				displayName = "Special Operations Brigade";
				author = "MokTech Industries";
				textures[] = {"\z\mti_armoury\addons\vehicles\barc\data\barc_MTI_co.paa"};
				factions[] = {"mti_faction_SOB"};
			};
		};
		author = "3rd Army Studios, MokTech Industries and Edonn";
		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Speeders";
		crew = "TAE_Unit_Veteran";
		typicalCargo[] = {"TAE_Unit_Veteran"};
		weapons[] = {"TAE_BARC_Repeater"};
		// Reduce rebound without changing spring stiffness or ride height.
		class Wheels: Wheels {
			class LF: LF { springDamperRate = 11250; };
			class LR: LR { springDamperRate = 11250; };
			class RF: RF { springDamperRate = 11250; };
			class RR: RR { springDamperRate = 11250; };
		};
		class PlayerSteeringCoefficients: PlayerSteeringCoefficients {
			maxTurnHundred = 0.65;
		};
	};
	class Helicopter_Base_H;
	class knd_KomrkFighter_VTOL_Dynamic_F;
	class knd_vehicles_skycat: Helicopter_Base_H {
		class Components {
			class SensorsManagerComponent {
				class Components;
			};
		};
	};
	class ls_vehicle_z98;
	class 3AS_Delta7_Base_F: Plane_Base_F {
		class Components;
		class TextureSources;
	};
	class mti_armoury_vehicles_delta_base: 3AS_Delta7_Base_F {
		class TextureSources: TextureSources {};
		class Components: Components {
			class SensorsManagerComponent {
				class Components;
			};
			class TransportPylonsComponent {
				class pylons {
					class pylons1;
					class pylons2;
					class pylons3;
					class pylons4;
				};
				class presets;
			};
		};
	};

	class TAE_Delta7_Interceptor: mti_armoury_vehicles_delta_base {
		reportRemoteTargets = 1;
		receiveRemoteTargets = 1;
		reportOwnPosition = 1;
		scope = 2;
		scopeCurator = 2;
		flaps = 0;
		flapsFrictionCoef = 0;
		displayName = "Delta-7 ""Ashen Wraith""";
		displayNameShort = "Delta-7 ""Ashen Wraith""";
		hiddenSelectionsTextures[] = {
			"\TAEVehicles\data\delta7\DEL7_Hull_Purple_DarkRed_co.paa",
			"3AS\3AS_Delta7\data\Delta7_Landing_Gear_co.paa",
			"3AS\3AS_Delta7\data\Delta7_Cockpit_co.paa",
			"3AS\3AS_Delta7\data\Delta7_Interfaces_ca.paa"
		};
		textureList[] = {"TAE_Purple_DarkRed", 1};
		mti_aircraft_hasSkins = 1;
		class TextureSources: TextureSources {
			class TAE_Purple_DarkRed {
				displayName = "Ashen Wraith";
				author = "3rd Army Studios and Edonn";
				factions[] = {};
				mti_aircraft_scope = 1;
				textures[] = {
					"\TAEVehicles\data\delta7\DEL7_Hull_Purple_DarkRed_co.paa",
					"3AS\3AS_Delta7\data\Delta7_Landing_Gear_co.paa",
					"3AS\3AS_Delta7\data\Delta7_Cockpit_co.paa",
					"3AS\3AS_Delta7\data\Delta7_Interfaces_ca.paa"
				};
			};
		};
		author = "3rd Army Studios, MokTech Industries and Edonn";
		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";
		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {"TAE_Unit_Pilot"};
		tf_hasLRradio = 1;
		tf_range = 100000;
		maxSpeed = 2000;
		altFullForce = 10000;
		altNoForce = 20000;
		// Test: disable automatic pitch alignment to the vertical flight path.
		draconicTorqueYCoef = 0;
		// 20% below the inherited 3AS hull armor of 60.
		armor = 48;
		// Two successive 15% increases: 32.25% above the inherited 3AS curve.
		thrustCoef[] = {1.98375,1.98375,2.116,2.3805,2.645,3.30625,3.9675,4.62875,3.30625,2.645,2.24825,1.98375,1.45475,1.3225,1.3225,1.3225};
		weapons[] = {"TAE_weapon_AA_Cannon", "ls_weapon_CMFlareLauncher"};
		magazines[] = {
			"mti_armoury_mag_AA_Cannon_Mag",
			"mti_armoury_mag_AA_Cannon_Mag",
			"mti_armoury_mag_AA_Cannon_Mag",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple",
			"ls_mag_240Rnd_CMFlareChaff_purple"
		};
		ace_cargo_space = 0;
		ace_cargo_hasCargo = 0;
		maximumLoad = 0;
		class TransportItems {};
		class TransportWeapons {};
		class TransportMagazines {};
		class TransportBackpacks {};
		// Explicitly override inherited cargo so ACE cannot fall back to SOB defaults.
		class ACE_Cargo {
			class Cargo {
				class _xx_mti_armoury_props_crates_resupply_open {
					type = "mti_armoury_props_crates_resupply_open";
					amount = 0;
				};
				class _xx_mti_armoury_props_crates_single_closed {
					type = "mti_armoury_props_crates_single_closed";
					amount = 0;
				};
			};
		};
		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class DataLinkSensorComponent: SensorTemplateDataLink {};
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						angleRangeHorizontal = 360;
						angleRangeVertical = 360;
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minSpeedThreshold = 0;
						maxSpeedThreshold = 0;
						class AirTarget {
							minRange = 100000;
							maxRange = 100000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
						class GroundTarget: AirTarget {
							minRange = 0;
							maxRange = 0;
						};
					};
				};
			};
			class TransportPylonsComponent: TransportPylonsComponent {
				class pylons: pylons {
					class pylons1: pylons1 {
						hardpoints[] = {"TAE_KOMRK_HP_AA"};
						attachment = "TAE_Komrk_mag_Lightning";
						maxWeight = 5000;
						turret[] = {};
					};
					class pylons2: pylons2 {
						hardpoints[] = {"TAE_KOMRK_HP_AA"};
						attachment = "TAE_Komrk_mag_Lightning";
						maxWeight = 5000;
						turret[] = {};
					};
					class pylons3: pylons3 {
						hardpoints[] = {"TAE_KOMRK_HP_AA"};
						attachment = "TAE_Komrk_mag_Lightning";
						maxWeight = 5000;
						turret[] = {};
					};
					class pylons4: pylons4 {
						hardpoints[] = {"TAE_KOMRK_HP_AA"};
						attachment = "TAE_Komrk_mag_Lightning";
						maxWeight = 5000;
						turret[] = {};
					};
					// Remove derived pylons before their bases to avoid retained ghost slots.
					delete Pylons7;
					delete pylons6;
					delete pylons5;
				};
				class presets: presets {
					delete Default;
					class TAE_Default {
						displayName = "Talon Interceptors";
						attachment[] = {"TAE_Komrk_mag_Lightning", "TAE_Komrk_mag_Lightning", "TAE_Komrk_mag_Lightning", "TAE_Komrk_mag_Lightning"};
					};
				};
			};
		};
	};

	class TAE_KomrkFighter_Transport_base: knd_KomrkFighter_VTOL_Dynamic_F {
		scope = 0;
		scopeCurator = 0;
		vtol = 4;
		flaps = 0;
		flapsFrictionCoef = 0;
		lockDetectionSystem = 30;
		incomingMissileDetectionSystem = 26;
		radarTargetSize = 0.6;
		visualTargetSize = 1;
		irTargetSize = 0.8;
		tf_hasLRradio = 1;
		tf_range = 100000;
	};

	class TAE_KomrkFighter_Transport: TAE_KomrkFighter_Transport_base {
		reportRemoteTargets = 1;
		receiveRemoteTargets = 1;
		reportOwnPosition = 1;
		class knd_vehicles_core_vivCargo {
			class knd_pak_crate { numberOf = 0; };
			class knd_resupply_jetpack { numberOf = 0; };
			class knd_resupply_AT { numberOf = 0; };
			class knd_resupply_ammo { numberOf = 0; };
			class knd_resupply_gadgets { numberOf = 0; };
			class knd_resupply_medical { numberOf = 0; };
			class knd_resupply_demo { numberOf = 0; };
			class knd_resupply_mortar { numberOf = 0; };
			// Cargo Bay is optional; use the terminal to load crates after fitting it.
			class TAE_Ammo_Crate { numberOf = 0; };
			class TAE_AT_Crate { numberOf = 0; };
			class TAE_Demo_Crate { numberOf = 0; };
			class TAE_GL_Crate { numberOf = 0; };
			class TAE_Medical_Crate { numberOf = 0; };
			class TAE_Mortar_Crate { numberOf = 0; };
			class TAE_JetpackFuel_Crate { numberOf = 0; };
		};
		class TransportItems {
			class _xx_knd_bacta { name = "knd_bacta"; count = 0; };
			class _xx_knd_defib { name = "knd_defib"; count = 0; };
			class _xx_knd_flarelauncher { name = "knd_flarelauncher"; count = 0; };
			class _xx_knd_jerrycan { name = "knd_jerrycan"; count = 0; };
			class _xx_knd_rapidfuse_500 { name = "knd_rapidfuse_500"; count = 0; };
			class _xx_knd_woundglue { name = "knd_woundglue"; count = 0; };
			class _xx_knd_cordrazine { name = "knd_cordrazine"; count = 0; };
			class _xx_knd_bactadressing { name = "knd_bactadressing"; count = 0; };
			class _xx_ACE_tourniquet { name = "ACE_tourniquet"; count = 0; };
			class _xx_ACE_epinephrine { name = "ACE_epinephrine"; count = 0; };
			class _xx_knd_symoxin { name = "knd_symoxin"; count = 0; };
			class _xx_ACE_EntrenchingTool { name = "ACE_EntrenchingTool"; count = 0; };
			class _xx_Medikit { name = "Medikit"; count = 0; };
			class _xx_Toolkit { name = "Toolkit"; count = 1; };
			class TinVerySmall { name = "knd_crates_ammoTin_verySmall"; count = 20; };
			class _xx_knd_crates_ammoTin_small { name = "knd_crates_ammoTin_small"; count = 20; };
			class _xx_knd_crates_ammoTin_large { name = "knd_crates_ammoTin_large"; count = 20; };
			class _xx_knd_jetpacks_fuelCan { name = "knd_jetpacks_fuelCan"; count = 40; };
			class Bacta1000 { name = "mti_armoury_props_medical_Bacta_Item_1000"; count = 20; };
			class PatchBoxes { name = "TAE_BactaPatch_Box"; count = 20; };
			class SprayBoxes { name = "TAE_BactaSpray_Box"; count = 20; };
		};
		class TransportWeapons {};
		class TransportMagazines {
			class _xx_knd_mag_galaar { magazine = "knd_mag_galaar"; count = 0; };
			class _xx_knd_mag_womprat_csw { magazine = "knd_mag_womprat_csw"; count = 0; };
		};
		class TransportBackpacks {
			class _xx_B_Parachute { backpack = "knd_droppack_mk5"; count = 0; };
		};
		scope = 2;
		scopeCurator = 2;
		displayName = "Kom'rk-Class Fighter Transport";
		author = "House Kandosii and Hondo";

		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";

		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {
			"TAE_Unit_Pilot"
		};

		ace_cargo_hasCargo = 0;
		ace_cargo_space = 0;

		hiddenSelections[] = {
			"camo1",
			"body",
			"r2",
			"r4",
			"r5",
			"r6",
			"r7",
			"e7",
			"ball_body",
			"ball_panel1",
			"ball_panel2",
			"bb2",
			"bb3",
			"bb8",
			"bb9",
			"cb23",
			"camo2",
			"camo3"
		};

		hiddenSelectionsTextures[] = {
			"TAEVehicles\data\komrk\base_fore_co.paa",
			"\y\knd\addons\astromechs\tx\newrepublic\chassis\chassis_co.paa",
			"",
			"",
			"",
			"",
			"",
			"\y\knd\addons\astromechs\tx\newrepublic\e7\e7_co.paa",
			"\y\knd\addons\astromechs\tx\bb2\camo1_co.paa",
			"",
			"\y\knd\addons\astromechs\tx\bb2\camo3_co.paa",
			"\y\knd\addons\astromechs\tx\bb2\bb2_co.paa",
			"",
			"",
			"",
			"",
			"TAEVehicles\data\komrk\base_aft_co.paa",
			"TAEVehicles\data\komrk\base_wing_co.paa"
		};

		class TextureSources {
			class base {
				displayName = "Base";
				author = "House Kandosii and Hondo";
				textures[] = {
					"TAEVehicles\data\komrk\base_fore_co.paa",
					"\y\knd\addons\astromechs\tx\newrepublic\chassis\chassis_co.paa",
					"",
					"",
					"",
					"",
					"",
					"\y\knd\addons\astromechs\tx\newrepublic\e7\e7_co.paa",
					"\y\knd\addons\astromechs\tx\bb2\camo1_co.paa",
					"",
					"\y\knd\addons\astromechs\tx\bb2\camo3_co.paa",
					"\y\knd\addons\astromechs\tx\bb2\bb2_co.paa",
					"",
					"",
					"",
					"",
					"TAEVehicles\data\komrk\base_aft_co.paa",
					"TAEVehicles\data\komrk\base_wing_co.paa"
				};
				factions[] = {};
			};
		};

		textureList[] = {
			"base", 1
		};

		class Components {
			class TransportCountermeasuresComponent {};

			class TransportPylonsComponent {
				UIPicture = "\y\knd\addons\vehicles_komrk\tx\3den_CA.paa";

				class pylons {
					class pylon1 {
						hardpoints[] = {"knd_vehicles_komrk_hardpoint_cargoBay"};
						attachment = "";
						priority = 1;
						maxweight = 5000;
						UIposition[] = {0.35,0.25};
						bay = 1;
					};

					class pylon2 {
						hardpoints[] = {
							"TAE_KOMRK_HP_AA"
						};
						attachment = "TAE_Komrk_mag_Typhoon";
						priority = 2;
						maxweight = 2500;
						UIposition[] = {0.45,0.15};
					};

					class pylon3: pylon2 {
						priority = 3;
						UIposition[] = {0.20,0.15};
						mirroredMissilePos = 2;
					};

					class pylon4 {
						hardpoints[] = {
							"TAE_KOMRK_HP_HAMMERS"
						};
						attachment = "";
						priority = 4;
						maxweight = 5000;
						UIposition[] = {0.55,0.40};
					};

					class Pylon5: pylon4 {
						priority = 5;
						UIposition[] = {0.10,0.40};
						mirroredMissilePos = 4;
					};

					class Pylon6 {
						hardpoints[] = {
							"TAE_KOMRK_HP_STALKERS",
							"TAE_KOMRK_HP_HAMMERS"
						};
						attachment = "TAE_Komrk_mag_Stalkers";
						priority = 6;
						maxweight = 2500;
						UIposition[] = {0.60,0.45};
					};

					class Pylon7: Pylon6 {
						priority = 7;
						UIposition[] = {0.05,0.45};
						mirroredMissilePos = 6;
					};

					class Pylon8 {
						hardpoints[] = {
							"TAE_KOMRK_HP_HAMMERS"
						};
						attachment = "TAE_Komrk_mag_Hammers";
						priority = 8;
						maxweight = 2500;
						UIposition[] = {0.50,0.55};
					};

					class Pylon9: Pylon8 {
						priority = 9;
						UIposition[] = {0.15,0.55};
						mirroredMissilePos = 8;
					};
				};

				class presets {
					class empty {
						displayName = "Empty";
						attachment[] = {};
					};

					class Default {
						displayName = "Default";
						attachment[] = {
							"",
							"TAE_Komrk_mag_Typhoon",
							"TAE_Komrk_mag_Typhoon",
							"",
							"",
							"TAE_Komrk_mag_Stalkers",
							"TAE_Komrk_mag_Stalkers",
							"TAE_Komrk_mag_Hammers",
							"TAE_Komrk_mag_Hammers"
						};
					};

					class Typhoon {
						displayName = "Pursuit";
						attachment[] = {
							"",
							"TAE_Komrk_mag_Typhoon",
							"TAE_Komrk_mag_Typhoon",
							"",
							"",
							"",
							"",
							"",
							""
						};
					};

					class Stalkers {
						displayName = "Wraith";
						attachment[] = {
							"",
							"",
							"",
							"",
							"",
							"TAE_Komrk_mag_Stalkers",
							"TAE_Komrk_mag_Stalkers",
							"",
							""
						};
					};

					class Hammers {
						displayName = "Firebrand";
						attachment[] = {
							"",
							"",
							"",
							"",
							"",
							"",
							"",
							"TAE_Komrk_mag_Hammers",
							"TAE_Komrk_mag_Hammers"
						};
					};

					class GroundAttack {
						displayName = "Ground Attack";
						attachment[] = {
							"",
							"TAE_Komrk_mag_Typhoon",
							"TAE_Komrk_mag_Typhoon",
							"",
							"",
							"",
							"",
							"TAE_Komrk_mag_Hammers",
							"TAE_Komrk_mag_Hammers"
						};
					};

					class SEAD {
						displayName = "SEAD";
						attachment[] = {
							"",
							"TAE_Komrk_mag_Typhoon",
							"TAE_Komrk_mag_Typhoon",
							"",
							"",
							"TAE_Komrk_mag_Stalkers",
							"TAE_Komrk_mag_Stalkers",
							"",
							""
						};
					};
				};
				class bays {
					class BayCenter {
						bayOpenTime = 1;
						openBayWhenWeaponSelected = 1;
						autoCloseWhenEmptyDelay = 2;
					};
				};
			};

			class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft {
				componentType = "VehicleSystemsDisplayManager";
				left = 1;
				defaultDisplay = "EmptyDisplay";

				class Components {
					class EmptyDisplay {
						componentType = "EmptyDisplayComponent";
					};

					class SensorDisplay {
						componentType = "SensorsDisplayComponent";
						range[] = {5000, 10000};
						resource = "RscCustomInfoSensors";
					};
				};
			};

			class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight {
				componentType = "VehicleSystemsDisplayManager";
				right = 1;
				defaultDisplay = "SensorDisplay";

				class Components {
					class EmptyDisplay {
						componentType = "EmptyDisplayComponent";
					};

					class SensorDisplay {
						componentType = "SensorsDisplayComponent";
						range[] = {5000, 10000};
						resource = "RscCustomInfoSensors";
					};
				};
			};

			class SensorsManagerComponent {
				class Components {
					class DataLinkSensorComponent: SensorTemplateDataLink {};
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						class AirTarget {
							minRange = 0;
							maxRange = 8000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};

						class GroundTarget {
							minRange = 0;
							maxRange = 8000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
					};
				};
			};
		};

		class UserActions {
			class OpenDoor {
				displayName = "Open Drop Bay";
				source = "user";
				radius = 5;
				onlyForPlayer = 1;
				condition = "player == currentPilot this && {alive this} && {this animationSourcePhase 'bay.1' == 0} && {this animationSourcePhase 'pylonIsEmpty.1' == 1 || {(((getAllPylonsInfo this) param [0, []]) param [3, '']) == 'knd_vehicles_komrk_cargoBayPylon'}}";
				statement = "['knd_komrk_bay',[this,true]] call CBA_fnc_globalEvent;";
				position = "";
			};

			class CloseDoor {
				displayName = "Close Drop Bay";
				source = "user";
				radius = 5;
				onlyForPlayer = 1;
				condition = "player == currentPilot this && {alive this} && {this animationSourcePhase 'bay.1' == 1} && {this animationSourcePhase 'pylonIsEmpty.1' == 1 || {(((getAllPylonsInfo this) param [0, []]) param [3, '']) == 'knd_vehicles_komrk_cargoBayPylon'}}";
				statement = "['knd_komrk_bay',[this,false]] call CBA_fnc_globalEvent;";
				position = "";
			};

			class throwPeopleOut: CloseDoor {
				displayName = "Eject Passengers";
				condition = "((player == currentPilot this) AND (alive this) AND ((this animationSourcePhase ""bay.1"") isEqualTo 1) AND ((this animationSourcePhase ""pylonIsEmpty.1"") isEqualTo 1))";
				statement = "this call knd_gadgets_core_fnc_ejectCargoBay; ['knd_komrk_bay',[this,false]] call CBA_fnc_globalEvent;";
			};
		};
		class ace_cargo {
			class cargo {
				class knd_resupply_jetpack { type = "knd_resupply_jetpack"; amount = 0; };
				class knd_resupply_AT { type = "knd_resupply_AT"; amount = 0; };
				class knd_resupply_ammo { type = "knd_resupply_ammo"; amount = 0; };
				class knd_resupply_medical { type = "knd_resupply_medical"; amount = 0; };
				class knd_vehicles_imperial_cph_captured { type = "knd_vehicles_imperial_cph_captured"; amount = 0; };
				class TAE_AT_Crate { type = "TAE_AT_Crate"; amount = 0; };
				class TAE_GL_Crate { type = "TAE_GL_Crate"; amount = 0; };
				class TAE_Mortar_Crate { type = "TAE_Mortar_Crate"; amount = 0; };
				class TAE_JetpackFuel_Crate {
					type = "TAE_JetpackFuel_Crate";
					amount = 0;
				};

				class TAE_Ammo_Crate {
					type = "TAE_Ammo_Crate";
					amount = 0;
				};

				class TAE_Demo_Crate {
					type = "TAE_Demo_Crate";
					amount = 0;
				};

				class TAE_Medical_Crate {
					type = "TAE_Medical_Crate";
					amount = 0;
				};
			};
		};
	};

	class TAE_Skycat_Transport: knd_vehicles_skycat {
		reportRemoteTargets = 1;
		receiveRemoteTargets = 1;
		reportOwnPosition = 1;
		class knd_vehicles_core_vivCargo {
			class knd_pak_crate { numberOf = 0; };
			class knd_resupply_jetpack { numberOf = 0; };
			class knd_resupply_AT { numberOf = 0; };
			class knd_resupply_ammo { numberOf = 0; };
			class knd_resupply_gadgets { numberOf = 0; };
			class knd_resupply_medical { numberOf = 0; };
			class knd_resupply_demo { numberOf = 0; };
			class knd_resupply_mortar { numberOf = 0; };
			class TAE_Ammo_Crate { numberOf = 1; };
			class TAE_AT_Crate { numberOf = 1; };
			class TAE_Demo_Crate { numberOf = 1; };
			class TAE_GL_Crate { numberOf = 1; };
			class TAE_Medical_Crate { numberOf = 1; };
			class TAE_Mortar_Crate { numberOf = 1; };
			class TAE_JetpackFuel_Crate { numberOf = 1; };
		};
		hiddenSelectionsTextures[] = {
			"\y\knd\addons\vehicles_skycat\tx\yellow\camo1_co.paa",
			"\y\knd\addons\vehicles_skycat\tx\yellow\camo2_co.paa",
			"\y\knd\addons\vehicles_skycat\tx\camo3_co.paa",
			"\y\knd\addons\vehicles_skycat\tx\camo4_co.paa",
			"\y\knd\addons\vehicles_skycat\tx\engines_co.paa"
		};
		textureList[] = {"yellow", 1};
		class TransportItems {
			class _xx_knd_bacta { name = "knd_bacta"; count = 0; };
			class _xx_knd_defib { name = "knd_defib"; count = 0; };
			class _xx_knd_flarelauncher { name = "knd_flarelauncher"; count = 0; };
			class _xx_knd_jerrycan { name = "knd_jerrycan"; count = 0; };
			class _xx_knd_rapidfuse_500 { name = "knd_rapidfuse_500"; count = 0; };
			class _xx_knd_woundglue { name = "knd_woundglue"; count = 0; };
			class _xx_knd_cordrazine { name = "knd_cordrazine"; count = 0; };
			class _xx_knd_bactadressing { name = "knd_bactadressing"; count = 0; };
			class _xx_ACE_tourniquet { name = "ACE_tourniquet"; count = 0; };
			class _xx_ACE_epinephrine { name = "ACE_epinephrine"; count = 0; };
			class _xx_knd_symoxin { name = "knd_symoxin"; count = 0; };
			class _xx_ACE_EntrenchingTool { name = "ACE_EntrenchingTool"; count = 0; };
			class _xx_Medikit { name = "Medikit"; count = 0; };
			class _xx_Toolkit { name = "Toolkit"; count = 1; };
			class TinVerySmall { name = "knd_crates_ammoTin_verySmall"; count = 20; };
			class _xx_knd_crates_ammoTin_small { name = "knd_crates_ammoTin_small"; count = 20; };
			class _xx_knd_crates_ammoTin_large { name = "knd_crates_ammoTin_large"; count = 20; };
			class _xx_knd_jetpacks_fuelCan { name = "knd_jetpacks_fuelCan"; count = 40; };
			class Bacta1000 { name = "mti_armoury_props_medical_Bacta_Item_1000"; count = 20; };
			class PatchBoxes { name = "TAE_BactaPatch_Box"; count = 20; };
			class SprayBoxes { name = "TAE_BactaSpray_Box"; count = 20; };
		};
		class TransportWeapons {};
		class TransportMagazines {
			class _xx_knd_mag_galaar { magazine = "knd_mag_galaar"; count = 0; };
			class _xx_knd_mag_womprat_csw { magazine = "knd_mag_womprat_csw"; count = 0; };
		};
		class TransportBackpacks {
			class _xx_B_Parachute { backpack = "knd_droppack_mk5"; count = 0; };
		};
		scope = 2;
		scopeCurator = 2;
		displayName = "SKYCAT/I Transport";
		author = "House Kandosii";

		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";

		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {
			"TAE_Unit_Pilot"
		};

		tf_hasLRradio = 1;
		tf_range = 100000;

		class Components: Components {
			class SensorsManagerComponent: SensorsManagerComponent {
				class Components: Components {
					class DataLinkSensorComponent: SensorTemplateDataLink {};
				};
			};
			class TransportCountermeasuresComponent {};

			class TransportPylonsComponent {
				UIPicture = "\y\knd\addons\vehicles_skycat\tx\pylons_ca.paa";

				class pylons {
					class pylon1 {
						hardpoints[] = {
							"TAE_SKYCAT_HP_MPR10"
						};
						attachment = "TAE_Skycat_mag_MPR10";
						priority = 10;
						maxweight = 300;
						UIposition[] = {0.31,0.10};
					};

					class pylon2: pylon1 {
						UIposition[] = {0.31,0.15};
						mirroredMissilePos = 1;
					};

					class pylon3 {
						hardpoints[] = {
							"TAE_SKYCAT_HP_TALON",
							"TAE_SKYCAT_HP_FIREBRAND"
						};
						attachment = "TAE_Skycat_mag_Talon";
						priority = 9;
						maxweight = 2500;
						UIposition[] = {0.51,0.35};
					};

					class pylon4: pylon3 {
						priority = 13;
						UIposition[] = {0.11,0.35};
						mirroredMissilePos = 3;
					};

					class pylon5 {
						hardpoints[] = {
							"TAE_SKYCAT_HP_FIREBRAND",
							"TAE_SKYCAT_HP_WRAITH"
						};
						attachment = "TAE_Skycat_mag_Firebrand";
						priority = 7;
						maxweight = 5000;
						UIposition[] = {0.41,0.25};
					};

					class pylon6: pylon5 {
						priority = 12;
						UIposition[] = {0.21,0.25};
						mirroredMissilePos = 5;
					};
				};

				class presets {
					class Empty {
						displayName = "Empty";
						attachment[] = {};
					};

					class Default {
						displayName = "Default";
						attachment[] = {
							"TAE_Skycat_mag_MPR10",
							"TAE_Skycat_mag_MPR10",
							"TAE_Skycat_mag_Talon",
							"TAE_Skycat_mag_Talon",
							"TAE_Skycat_mag_Firebrand",
							"TAE_Skycat_mag_Firebrand"
						};
					};
				};
			};
		};

		ace_cargo_hasCargo = 0;
		ace_cargo_space = 0;
		class ace_cargo {
			class cargo {
				class knd_resupply_jetpack { type = "knd_resupply_jetpack"; amount = 0; };
				class knd_resupply_AT { type = "knd_resupply_AT"; amount = 0; };
				class knd_resupply_ammo { type = "knd_resupply_ammo"; amount = 0; };
				class knd_resupply_medical { type = "knd_resupply_medical"; amount = 0; };
				class knd_resupply_gadgets { type = "knd_resupply_gadgets"; amount = 0; };
				class knd_resupply_mortar { type = "knd_resupply_mortar"; amount = 0; };
				class knd_resupply_demo { type = "knd_resupply_demo"; amount = 0; };
				class knd_PAK_crate { type = "knd_PAK_crate"; amount = 0; };
				class TAE_AT_Crate { type = "TAE_AT_Crate"; amount = 0; };
				class TAE_GL_Crate { type = "TAE_GL_Crate"; amount = 0; };
				class TAE_Mortar_Crate { type = "TAE_Mortar_Crate"; amount = 0; };
				class TAE_JetpackFuel_Crate {
					type = "TAE_JetpackFuel_Crate";
					amount = 0;
				};

				class TAE_Ammo_Crate {
					type = "TAE_Ammo_Crate";
					amount = 0;
				};

				class TAE_Demo_Crate {
					type = "TAE_Demo_Crate";
					amount = 0;
				};

				class TAE_Medical_Crate {
					type = "TAE_Medical_Crate";
					amount = 0;
				};
			};
		};
	};

	class TAE_Z98_Headhunter_base: ls_vehicle_z98 {
		scope = 0;
		scopeCurator = 0;
		vtol = 4;
		flaps = 0;
		flapsFrictionCoef = 0;
		lockDetectionSystem = 30;
		incomingMissileDetectionSystem = 26;
		radarTargetSize = 0.3;
		visualTargetSize = 0.7;
		irTargetSize = 0.5;
		tf_hasLRradio = 1;
		tf_range = 100000;
		aileronSensitivity = 0.7;
		aileronControlsSensitivityCoef = 2.8;
		elevatorSensitivity = 1.1;
	};

	class TAE_Z98_Headhunter: TAE_Z98_Headhunter_base {
		reportRemoteTargets = 1;
		receiveRemoteTargets = 1;
		reportOwnPosition = 1;
		scope = 2;
		scopeCurator = 2;
		displayName = "Z-98 Interceptor";
		author = "Legion Studios and Hondo";

		side = 2;
		faction = "TAE_Faction_HouseKarr";
		editorSubcategory = "TAE_EdSubcat_HouseKarr_Aircraft";

		availableForSupportTypes[] = {
			"CAS_Bombing",
			"CAS_Heli"
		};

		crew = "TAE_Unit_Pilot";
		typicalCargo[] = {
			"TAE_Unit_Pilot"
		};

		weapons[] = {
			"TAE_Z98_Heavy_Cannon",
			"Laserdesignator_mounted",
			"ls_weapon_CMFlareLauncher"
		};

		magazines[] = {
			"mti_armoury_mag_Z95_Cannon_Mag",
			"mti_armoury_mag_Z95_Cannon_Mag",
			"mti_armoury_mag_Z95_Cannon_Mag",
			"Laserbatteries",
			"192Rnd_CMFlare_Chaff_Magazine",
			"192Rnd_CMFlare_Chaff_Magazine"
		};

		laserScanner = 1;

		hiddenSelections[] = {
			"camo1",
			"camo2"
		};

		hiddenSelectionsTextures[] = {
			"TAEVehicles\data\z98\pirate_blue_hull_co.paa",
			"\ls\core\addons\vehicles_z98\data\cockpit_co.paa"
		};

		class TextureSources {
			class base {
				displayName = "Louis Vuitton Version";
				author = "Legion Studios and Hondo";
				factions[] = {};
				textures[] = {
					"TAEVehicles\data\z98\base_hull_co.paa",
					"\ls\core\addons\vehicles_z98\data\cockpit_co.paa"
				};
			};
			
			class PirateBlue {
				displayName = "Blue and Black (Pirate Rework)";
				author = "House Kandosii and Hondo";
				factions[] = {};
				textures[] = {
					"TAEVehicles\data\z98\pirate_blue_hull_co.paa",
					"\ls\core\addons\vehicles_z98\data\cockpit_co.paa"
				};
			};
			class Grey {
				displayName = "Grey";
				author = "Legion Studios";
				factions[] = {};
				textures[] = {
					"\ls\core\addons\vehicles_z98\data\hull_grey_co.paa",
					"\ls\core\addons\vehicles_z98\data\cockpit_co.paa"
				};
			};
		};

		textureList[] = {
			"Grey", 0,
			"base", 0,
			"PirateBlue", 1
		};

		class Components {
			class TransportCountermeasuresComponent {};

			class TransportPylonsComponent {
				UIPicture = "\ls\core\addons\vehicles_z98\data\ui\z98_3den_ca.paa";

				class pylons {
					class pylons1 {
						hardpoints[] = {
							"TAE_Z98_HP_INNER"
						};
						attachment = "";
						priority = 1;
						maxweight = 5000;
						UIposition[] = {0.42,0.36};
					};

					class pylons2 {
						hardpoints[] = {
							"TAE_Z98_HP_INNER"
						};
						attachment = "";
						priority = 1;
						maxweight = 5000;
						UIposition[] = {0.42,0.19};
					};

					class pylons3 {
						hardpoints[] = {
							"TAE_Z98_HP_MIDDLE"
						};
						attachment = "TAE_Z98_mag_Hammers";
						priority = 2;
						maxweight = 2500;
						UIposition[] = {0.42,0.12};
					};

					class pylons4 {
						hardpoints[] = {
							"TAE_Z98_HP_MIDDLE"
						};
						attachment = "TAE_Z98_mag_Hammers";
						priority = 2;
						maxweight = 2500;
						UIposition[] = {0.42,0.43};
					};

					class pylons5 {
						hardpoints[] = {
							"TAE_Z98_HP_OUTER_AA"
						};
						attachment = "TAE_Z98_mag_Lightning";
						priority = 3;
						maxweight = 300;
						UIposition[] = {0.42,0.50};
					};

					class pylons6 {
						hardpoints[] = {
							"TAE_Z98_HP_OUTER_AA"
						};
						attachment = "TAE_Z98_mag_Lightning";
						priority = 3;
						maxweight = 300;
						UIposition[] = {0.42,0.05};
					};
				};

				class presets {
					class empty {
						displayName = "Empty";
						attachment[] = {};
					};

					class Default {
						displayName = "Default";
						attachment[] = {
							"",
							"",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Lightning",
							"TAE_Z98_mag_Lightning"
						};
					};

					class AirSuperiority {
						displayName = "Air Superiority";
						attachment[] = {
							"TAE_Z98_mag_Hurricane",
							"TAE_Z98_mag_Hurricane",
							"TAE_Z98_mag_Hurricane",
							"TAE_Z98_mag_Hurricane",
							"TAE_Z98_mag_Typhoon",
							"TAE_Z98_mag_Typhoon"
						};
					};

					class GroundAttack {
						displayName = "Ground Attack";
						attachment[] = {
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Hammers",
							"",
							"",
							"TAE_Z98_mag_Lightning",
							"TAE_Z98_mag_Lightning"
						};
					};

					class SEAD {
						displayName = "SEAD";
						attachment[] = {
							"TAE_Z98_mag_Stalkers",
							"TAE_Z98_mag_Stalkers",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Typhoon",
							"TAE_Z98_mag_Typhoon"
						};
					};

					class Seismic {
						displayName = "Seismic";
						attachment[] = {
							"TAE_Z98_mag_DB78",
							"TAE_Z98_mag_DB78",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Hammers",
							"TAE_Z98_mag_Lightning",
							"TAE_Z98_mag_Lightning"
						};
					};
				};
			};

			class VehicleSystemsDisplayManagerComponentLeft: DefaultVehicleSystemsDisplayManagerLeft {
				componentType = "VehicleSystemsDisplayManager";
				left = 1;
				defaultDisplay = "EmptyDisplay";

				class Components {
					class EmptyDisplay {
						componentType = "EmptyDisplayComponent";
					};

					class SensorDisplay {
						componentType = "SensorsDisplayComponent";
						range[] = {8000, 16000, 32000};
						resource = "RscCustomInfoSensors";
					};
				};
			};

			class VehicleSystemsDisplayManagerComponentRight: DefaultVehicleSystemsDisplayManagerRight {
				componentType = "VehicleSystemsDisplayManager";
				right = 1;
				defaultDisplay = "SensorDisplay";

				class Components {
					class EmptyDisplay {
						componentType = "EmptyDisplayComponent";
					};

					class SensorDisplay {
						componentType = "SensorsDisplayComponent";
						range[] = {8000, 16000, 32000};
						resource = "RscCustomInfoSensors";
					};
				};
			};

			class SensorsManagerComponent {
				class Components {
					class DataLinkSensorComponent: SensorTemplateDataLink {};
					class ActiveRadarSensorComponent: SensorTemplateActiveRadar {
						// Compensate for small radar signatures and remove look-down clutter filtering.
						angleRangeHorizontal = 360;
						angleRangeVertical = 360;
						groundNoiseDistanceCoef = -1;
						maxGroundNoiseDistance = -1;
						minSpeedThreshold = 0;
						maxSpeedThreshold = 0;
						class AirTarget {
							minRange = 100000;
							maxRange = 100000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};

						class GroundTarget {
							minRange = 100000;
							maxRange = 100000;
							objectDistanceLimitCoef = -1;
							viewDistanceLimitCoef = -1;
						};
					};
				};
			};
		};
	};
};
