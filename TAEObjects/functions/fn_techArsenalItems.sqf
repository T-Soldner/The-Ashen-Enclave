// Kandosii stores both launchers and their consumables as inventory items.
[
	"knd_buckler", "knd_sonar_device",
	"knd_wristrocketlauncher", "TAE_knd_wristrocket", "TAE_knd_wristrocket_unguided",
	"knd_dartlauncher", "knd_superdart", "knd_stimdart"
] select {isClass (configFile >> "CfgWeapons" >> _x)}
