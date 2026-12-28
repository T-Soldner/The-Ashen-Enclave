class CfgPatches {
    class TAEDrones_ReconCompat {
        // KND's current knd_vehicles_drones.pbo literally declares CfgPatches/COMPONENT.
        requiredAddons[] = {"TAEDrones", "knd_vehicles_core", "COMPONENT"};
        skipWhenMissingDependencies = 1;
        units[] = {};
        weapons[] = {};
    };
};

class CfgAmmo {
    class GrenadeHand;
    class knd_vehicles_drones_reconDrone_ammo: GrenadeHand {
        simulation = "shotGrenade";
        hit = 0;
        indirectHit = 0;
        indirectHitRange = 0;
        explosive = 0;
        ace_frag_skip = 1;
        ace_frag_force = 0;
        explosionEffects = "";
        craterEffects = "";
        // Deployment is timed from release, not ACE priming. Expiry only cleans up.
        timeToLive = 30;
        explosionTime = 60;
    };
};

class CfgMagazines {
    class HandGrenade;
    class knd_vehicles_drones_reconDrone_throwable: HandGrenade {
        // Exclude only this magazine from KND's deploy-on-projectile-deletion cache.
        knd_vehicles_drones_isThrowable = 0;
    };
};

class CfgFunctions {
    class TAEDrones {
        class ReconCompat {
            file = "TAEDrones\ReconCompat";
            class initReconThrow {postInit = 1;};
            class deployReconDrone {};
        };
    };
};
