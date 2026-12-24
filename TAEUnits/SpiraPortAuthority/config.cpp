#include "..\group_macros.hpp"

class CfgPatches {
    class TAESpiraPortAuthority {
        name = "TAE Spira Port Authority";
        requiredVersion = 2.18;
        requiredAddons[] = {
            "A3_Characters_F", "A3_Weapons_F", "SFA_Telos_Equipment", "SFA_Czerka_Equipment",
            "SFA_Republic_Equipment", "SFA_sith_Equipment", "SFA_Weapons_Core",
            "SFA_Weapons_N", "SFA_Weapons_R", "ls_characters", "JLTS_C_Intel",
            "ace_captives", "ace_medical_treatment"
        };
        units[] = {
            "TAE_SPA_Patrol",
            "TAE_SPA_ArmedPatrol",
            "TAE_SPA_Security",
            "TAE_SPA_Sergeant",
            "TAE_SPA_Lieutenant",
            "TAE_SPA_Captain",
            "TAE_SPA_Medic",
            "TAE_SPA_Customs",
            "TAE_SPA_Inspector",
            "TAE_SPA_Response",
            "TAE_SPA_ResponseLeader",
            "TAE_SPA_ResponseMedic",
            "TAE_SPA_Director"
        };
        weapons[] = {};
    };
};

class CfgFactionClasses {
    class TAE_Faction_SPA {
        displayName = "[TAE] Spira Port Authority";
        side = 2;
        priority = 2;
    };
};

class CfgEditorCategories {
    class TAE_EdCat_SPA { displayName = "[TAE] Spira Port Authority"; };
};

#define SPA_BASE \
    scope = 1; \
    scopeCurator = 0; \
    side = 2; \
    faction = "TAE_Faction_SPA"; \
    editorCategory = "TAE_EdCat_SPA"; \
    editorSubcategory = "EdSubcat_Personnel"; \
    backpack = ""; \
    attendant = 0; \
    role = "Rifleman"; \
    headgearList[] = {}; \
    class TransportItems {};

#define SPA_LINKS(HAT) "ls_vest_invisible_armorLevel3", HAT, "ItemRadio", "ItemMap", "ItemCompass", "ItemWatch"
#define SPA_DUTY "ACE_CableTie", "ACE_CableTie", "ACE_fieldDressing", "ACE_fieldDressing", "ACE_tourniquet"
#define SPA_MEDICAL SPA_DUTY, "ACE_fieldDressing", "ACE_fieldDressing", "ACE_packingBandage", "ACE_packingBandage", "ACE_epinephrine", "ACE_morphine", "ACE_salineIV_500"
#define SPA_SIGNALS "SmokeShell", "Chemlight_green", "Chemlight_green"
// Include the loaded magazine in addition to the carried spares.
#define SPA_SIDEARM "SFA_DH45_Pistol_mag", "SFA_DH45_Pistol_mag", "SFA_DH45_Pistol_mag", SPA_SIGNALS
#define SPA_FOUR(MAG) MAG, MAG, MAG, MAG
#define SPA_PUBLIC \
    scope = 2; \
    scopeCurator = 2;

class CfgVehicles {
    class SFA_Telos_RFL;
    class SFA_Rep_Naval_Officer;
    class TAE_SPA_Base: SFA_Telos_RFL {
        SPA_BASE
        uniformClass = "SFA_TS_Uniform";
    };
    class TAE_SPA_NavalBase: SFA_Rep_Naval_Officer {
        SPA_BASE
        uniformClass = "SFA_Naval_Officer_Uniform";
    };

    class TAE_SPA_Patrol: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Patrol Officer";
        weapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_SIDEARM};
        respawnMagazines[] = {SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_CZ_Contractor_Hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_CZ_Contractor_Hat")};
    };

    class TAE_SPA_ArmedPatrol: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Armed Patrol Officer";
        weapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_Security: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Port Security Officer";
        weapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_Sergeant: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Patrol Sergeant";
        backpack = "SFA_Republic_backpack_ALD_LR";
        weapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_Lieutenant: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Port Lieutenant";
        weapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_SIDEARM};
        respawnMagazines[] = {SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
    };

    class TAE_SPA_Captain: TAE_SPA_NavalBase {
        SPA_PUBLIC
        displayName = "Port Captain";
        weapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_SIDEARM};
        respawnMagazines[] = {SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
    };

    class TAE_SPA_Medic: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Port Medic";
        attendant = 1;
        role = "CombatLifeSaver";
        icon = "iconManMedic";
        backpack = "SFA_Republic_backpack_Med";
        weapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        items[] = {SPA_MEDICAL};
        respawnItems[] = {SPA_MEDICAL};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_Customs: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Customs Officer";
        weapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_SIDEARM};
        respawnMagazines[] = {SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
    };

    class TAE_SPA_Inspector: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Customs Inspector";
        weapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_SIDEARM};
        respawnMagazines[] = {SPA_SIDEARM};
        items[] = {SPA_DUTY, "JLTS_intel_datapad_civ"};
        respawnItems[] = {SPA_DUTY, "JLTS_intel_datapad_civ"};
        linkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
    };

    class TAE_SPA_Response: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Response Officer";
        weapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_ResponseLeader: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Response Team Leader";
        backpack = "SFA_Republic_backpack_ALD_LR";
        weapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_rifle", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag"), SPA_FOUR("SFA_Arkanian_mag"), SPA_SIDEARM};
        items[] = {SPA_DUTY};
        respawnItems[] = {SPA_DUTY};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_ResponseMedic: TAE_SPA_Base {
        SPA_PUBLIC
        displayName = "Response Medic";
        attendant = 1;
        role = "CombatLifeSaver";
        icon = "iconManMedic";
        backpack = "SFA_Republic_backpack_Med";
        weapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        respawnWeapons[] = {"SFA_KOTOR_Arkanian_C", "SFA_Arkanian_p", "Throw", "Put"};
        magazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        respawnMagazines[] = {SPA_FOUR("SFA_Arkanian_mag_C"), SPA_FOUR("SFA_Arkanian_mag_C"), SPA_SIDEARM};
        items[] = {SPA_MEDICAL};
        respawnItems[] = {SPA_MEDICAL};
        linkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_TS_Helmet")};
    };

    class TAE_SPA_Director: TAE_SPA_NavalBase {
        SPA_PUBLIC
        displayName = "Port Director";
        weapons[] = {"Throw", "Put"};
        respawnWeapons[] = {"Throw", "Put"};
        magazines[] = {SPA_SIGNALS};
        respawnMagazines[] = {SPA_SIGNALS};
        items[] = {"ACE_fieldDressing", "ACE_tourniquet"};
        respawnItems[] = {"ACE_fieldDressing", "ACE_tourniquet"};
        linkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
        respawnLinkedItems[] = {SPA_LINKS("SFA_Moff_hat")};
    };
};

class CfgGroups {
    class Indep {
        class TAE_Faction_SPA {
            name = "[TAE] Spira Port Authority";
            class Infantry {
                name = "Port Security";
                class TAE_SPA_PatrolGroup {
                    name = "Quayside Patrol";
                    side = 2;
                    faction = "TAE_Faction_SPA";
                    TAE_GROUP_MEMBER(Unit0, 2, "TAE_SPA_Patrol", "CORPORAL", 0, 0, 0)
                    TAE_GROUP_MEMBER(Unit1, 2, "TAE_SPA_Patrol", "PRIVATE", 3, -3, 0)
                };
                class TAE_SPA_SecurityGroup {
                    name = "Terminal Security";
                    side = 2;
                    faction = "TAE_Faction_SPA";
                    TAE_GROUP_MEMBER(Unit0, 2, "TAE_SPA_Sergeant", "SERGEANT", 0, 0, 0)
                    TAE_GROUP_MEMBER(Unit1, 2, "TAE_SPA_Security", "PRIVATE", 3, -3, 0)
                    TAE_GROUP_MEMBER(Unit2, 2, "TAE_SPA_ArmedPatrol", "PRIVATE", -3, -3, 0)
                    TAE_GROUP_MEMBER(Unit3, 2, "TAE_SPA_Medic", "PRIVATE", 0, -6, 0)
                };
                class TAE_SPA_CustomsGroup {
                    name = "Customs Inspection";
                    side = 2;
                    faction = "TAE_Faction_SPA";
                    TAE_GROUP_MEMBER(Unit0, 2, "TAE_SPA_Inspector", "SERGEANT", 0, 0, 0)
                    TAE_GROUP_MEMBER(Unit1, 2, "TAE_SPA_Customs", "PRIVATE", 3, -3, 0)
                    TAE_GROUP_MEMBER(Unit2, 2, "TAE_SPA_Patrol", "PRIVATE", -3, -3, 0)
                };
                class TAE_SPA_ResponseGroup {
                    name = "Port Response Team";
                    side = 2;
                    faction = "TAE_Faction_SPA";
                    TAE_GROUP_MEMBER(Unit0, 2, "TAE_SPA_ResponseLeader", "SERGEANT", 0, 0, 0)
                    TAE_GROUP_MEMBER(Unit1, 2, "TAE_SPA_Response", "PRIVATE", 3, -3, 0)
                    TAE_GROUP_MEMBER(Unit2, 2, "TAE_SPA_Response", "PRIVATE", -3, -3, 0)
                    TAE_GROUP_MEMBER(Unit3, 2, "TAE_SPA_ResponseMedic", "PRIVATE", 0, -6, 0)
                };
            };
        };
    };
};
