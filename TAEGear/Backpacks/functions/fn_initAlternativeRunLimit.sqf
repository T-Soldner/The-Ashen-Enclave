if (!hasInterface) exitWith {};

// Wait until both optional addons have finished registering their functions.
[{
	!isNil "WBK_AlternativeRunning_StartMoving" && {!isNil "bocr_main_fnc_chestpack"}
}, {
	if (!isNil "TAE_originalAlternativeRun") exitWith {};
	TAE_originalAlternativeRun = WBK_AlternativeRunning_StartMoving;
	TAE_alternativeRunStates = [
		"arma_alternativerunwithlauncher", "arma_alternativepistol",
		"arma_alternativerun_water_light", "arma_alternativerun",
		"arma_alternativerunlowered", "arma_alternativerun_water_heavy",
		"arma_alternativerun_ww2style"
	];

	// The upstream action is a toggle. Always let it stop an existing run.
	WBK_AlternativeRunning_StartMoving = {
		if (!(toLower animationState _this in TAE_alternativeRunStates) &&
			{([_this] call bocr_main_fnc_chestpack) != ""}) exitWith {
			hintSilent "Sprinting with this weight would likely cause bone damage.";
		};
		_this call TAE_originalAlternativeRun
	};

	[{
		if (alive player && {toLower animationState player in TAE_alternativeRunStates} &&
			{([player] call bocr_main_fnc_chestpack) != ""}) then {
			player call TAE_originalAlternativeRun;
		};
	}, 0.25] call CBA_fnc_addPerFrameHandler;
}, [], 60] call CBA_fnc_waitUntilAndExecute;
