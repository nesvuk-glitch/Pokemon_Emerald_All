SeviiOneIsland_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SeviiOneIsland_PokemonCenter_1F_OnTransition
	.byte 0

SeviiOneIsland_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_SEVII_ONE_ISLAND
	end

SeviiOneIsland_PokemonCenter_1F_EventScript_2::
	msgbox SeviiOneIsland_PokemonCenter_1F_Text_Celio, MSGBOX_NPC
	end
SeviiOneIsland_PokemonCenter_1F_EventScript_3::
	msgbox SeviiOneIsland_PokemonCenter_1F_Text_Boy, MSGBOX_NPC
	end
SeviiOneIsland_PokemonCenter_1F_EventScript_4::
	msgbox SeviiOneIsland_PokemonCenter_1F_Text_Hiker, MSGBOX_NPC
	end
SeviiOneIsland_PokemonCenter_1F_EventScript_5::
	msgbox SeviiOneIsland_PokemonCenter_1F_Text_Girl, MSGBOX_NPC
	end

SeviiOneIsland_PokemonCenter_1F_EventScript_Sign1::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign2::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign3::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign4::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign5::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign6::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign7::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign8::
SeviiOneIsland_PokemonCenter_1F_EventScript_Sign9::
	msgbox SeviiOneIsland_PokemonCenter_1F_Text_Machine, MSGBOX_SIGN
	end

SeviiOneIsland_PokemonCenter_1F_Text_Machine:
	.string "CELIO's network equipment.\p"
	.string "Lights blink as data travels\n"
	.string "between ONE ISLAND and HOENN.$"
SeviiOneIsland_PokemonCenter_1F_Text_Celio:
	.string "CELIO: Welcome! I look after\n"
	.string "the islands' POKéMON network.\p"
	.string "Your PC connects to the same BOXES\n"
	.string "you use back in HOENN.$"
SeviiOneIsland_PokemonCenter_1F_Text_Boy:
	.string "The nurse can heal your POKéMON.\n"
	.string "Traveling is easier with good friends!$"
SeviiOneIsland_PokemonCenter_1F_Text_Hiker:
	.string "I'm resting here until the paths\n"
	.string "outside town reopen.$"
SeviiOneIsland_PokemonCenter_1F_Text_Girl:
	.string "The boat to LILYCOVE is waiting\n"
	.string "at the harbor south of town.$"
