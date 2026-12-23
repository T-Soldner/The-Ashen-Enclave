// Kandosii stores both launchers and their consumables as inventory items.
[
	"knd_buckler", "knd_sonar_device",
	"knd_wristrocketlauncher", "knd_wristrocket", "knd_wristrocket_unguided",
	"knd_dartlauncher", "knd_superdart", "knd_stimdart"
] select {isClass (configFile >> "CfgWeapons" >> _x)}
