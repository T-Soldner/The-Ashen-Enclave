params [["_unit", player, [objNull]]];

if (!hasInterface || {isNull _unit} || {!local _unit}) exitWith {};
if (_unit getVariable ["TAE_quartermasterDiaryAdded", false]) exitWith {};

_unit setVariable ["TAE_quartermasterDiaryAdded", true];
_unit createDiarySubject ["TAE_Quartermaster", "TAE Quartermaster"];

private _content =
	"<font size='18' color='#D6B85A'>Quartermaster and Specializations</font><br/><br/>" +
	"The Quartermaster manages specialization equipment. Choose specializations totaling no more than <font color='#E24A4A'>10 points</font>.<br/><br/>" +
	"<font color='#D6B85A'>Rising Phoenix - 4 points</font><br/>JT-12, JT-13 and MS-EJT4 Jet Packs (non-missile-capable)<br/><br/>" +
	"<font color='#D6B85A'>Lancer - 7 points</font><br/>Z-4, Z-6 and Z-12 Jet Packs (missile-capable)<br/><br/>" +
	"<font color='#D6B85A'>Marksman - 3 points</font><br/>DW-32S, T-21, T-21B, A310, BR-77, MK Blaster<br/><br/>" +
	"<font color='#D6B85A'>AT/AA - 7 points</font><br/>HH-12 Launcher, PLX-1<br/><br/>" +
	"<font color='#D6B85A'>Grenadier - 4 points</font><br/>A280 UGL, DP-23 UGL, E-11 UGL, E-10 UGL, DC-15S UGL, MPL-57, Bowcaster, EE-2<br/><br/>" +
	"<font color='#D6B85A'>CQC - 3 points</font><br/>DP-23, Scattergun, EE-4, DC-23, SX-21, T-14 Blaster Repeater<br/><br/>" +
	"<font color='#D6B85A'>Demolitions - 5 points</font><br/>Explosives and in-game engineer permissions<br/><br/>" +
	"<font color='#D6B85A'>Tech - 4 points</font><br/>Engineer permissions, Fusion Cutter, Buckler Shield, 20 m sonar, guided and unguided wrist rockets, Super Darts and Stim Darts.<br/><br/>" +
	"<font color='#D6B85A'>Communications - 2 points</font><br/>LR backpack variants<br/><br/>" +
	"<font color='#D6B85A'>Heavy Weapons - 5 points</font><br/>DLT-19, FWMB-10, RT-97C, M-41, Z-6, DC-15LE, HPB-14, JD-70 Rancor<br/><br/>" +
	"<font color='#D6B85A'>Sniper - 6 points</font><br/>DLT-19X, 773, IQA, IQA-11a, Galaar-90, Galaar-90a, DC-15X, NT-242, LW-7, Westar Sniper, Amban Phase-Pulse Rifle<br/><br/>" +
	"<font color='#D6B85A'>Standard Equipment - 0 points</font><br/>A180, A180 Stock, A180 Rifle, A280, A280C, A295, A300, A280CFE, E-11 variants, E-5, A475, DH-17 Rifle, DH-17, E-10, E-22, EE-3, F-78, Galaar-15, SB-B3, Westar-35C, Westar-35S, ZH-73, DC-15S, DC-15A, EE-3B<br/><br/>" +
	"<font color='#D6B85A'>Pilot - 8 points</font><br/>Pilot and engineer permissions<br/><br/>" +
	"<font color='#D6B85A'>CSW - 8 points</font><br/>Mortar, E-Web, JD-19 Womprat (Tripod, Gun and Battery), Autonomous AA Turret, Autonomous AT Turret<br/><br/>" +
	"<font color='#D6B85A'>Droidsmith - 3 points</font><br/>Seeker Droid, DSH-1 Probe Droid and MSE-6 (standard, GMC and Spyro). Manual MSE-6 detonation and RC40 HE rounds require both Droidsmith and Demolitions.<br/><br/>" +
	"<font color='#D6B85A'>Medic - 5 points</font><br/>In-game medical permissions";

_unit createDiaryRecord [
	"TAE_Quartermaster",
	["Specializations - 10 Point Maximum", _content]
];
