SeviiOneIsland_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SeviiOneIsland_OnTransition
	.byte 0

SeviiOneIsland_OnTransition:
	setescapewarp MAP_SEVII_ONE_ISLAND, 14, 6
	end

SeviiOneIsland_EventScript_1::
	msgbox SeviiOneIsland_Text_Welcome, MSGBOX_NPC
	end

SeviiOneIsland_EventScript_2::
	msgbox SeviiOneIsland_Text_Climate, MSGBOX_NPC
	end

SeviiOneIsland_EventScript_Sign1::
	msgbox SeviiOneIsland_Text_Island, MSGBOX_SIGN
	end

SeviiOneIsland_EventScript_Sign2::
	msgbox SeviiOneIsland_Text_Center, MSGBOX_SIGN
	end

SeviiOneIsland_EventScript_DepartFromHoenn::
	lock
	faceplayer
	goto_if_unset FLAG_SYS_GAME_CLEAR, SeviiOneIsland_EventScript_NotChampion
	msgbox SeviiOneIsland_Text_Depart, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SeviiOneIsland_EventScript_Cancel
	closemessage
	playse SE_SHIP
	warp MAP_SEVII_ONE_ISLAND_HARBOR, 8, 5
	waitstate
	releaseall
	end

SeviiOneIsland_EventScript_NotChampion::
	msgbox SeviiOneIsland_Text_NotChampion, MSGBOX_DEFAULT
	release
	end

SeviiOneIsland_EventScript_ReturnToHoenn::
	lock
	faceplayer
	msgbox SeviiOneIsland_Text_Return, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SeviiOneIsland_EventScript_Cancel
	closemessage
	playse SE_SHIP
	warp MAP_LILYCOVE_CITY_HARBOR, 5, 13
	waitstate
	releaseall
	end

SeviiOneIsland_EventScript_Cancel::
	msgbox SeviiOneIsland_Text_Cancel, MSGBOX_DEFAULT
	release
	end

SeviiOneIsland_EventScript_Nurse::
	lock
	faceplayer
	msgbox gText_WouldYouLikeToRestYourPkmn, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SeviiOneIsland_EventScript_NurseGoodbye
	closemessage
	fadescreen FADE_TO_BLACK
	special HealPlayerParty
	callnative UpdateFollowingPokemon
	incrementgamestat GAME_STAT_USED_POKECENTER
	playfanfare MUS_HEAL
	waitfanfare
	fadescreen FADE_FROM_BLACK
	msgbox gText_RestoredPkmnToFullHealth, MSGBOX_DEFAULT
SeviiOneIsland_EventScript_NurseGoodbye::
	msgbox gText_WeHopeToSeeYouAgain, MSGBOX_DEFAULT
	release
	end

SeviiOneIsland_Text_Welcome:
	.string "Welcome to ONE ISLAND!\n"
	.string "Our ferry now sails to HOENN.\p"
	.string "The harbor is just south of town.$"
SeviiOneIsland_Text_Climate:
	.string "The warm sea breeze feels wonderful.\p"
	.string "The paths beyond town are closed\n"
	.string "while the islanders repair them.$"
SeviiOneIsland_Text_Island:
	.string "ONE ISLAND\n"
	.string "Friends Gather at Knot Island$"
SeviiOneIsland_Text_Center:
	.string "POKéMON NETWORK CENTER\n"
	.string "Rest, recover, and stay connected!$"
SeviiOneIsland_Text_Depart:
	.string "Our new ferry sails to ONE ISLAND\n"
	.string "in the SEVII ISLANDS.\p"
	.string "Would you like to come aboard?$"
SeviiOneIsland_Text_NotChampion:
	.string "A new route to the SEVII ISLANDS\n"
	.string "will open after your LEAGUE challenge.$"
SeviiOneIsland_Text_Return:
	.string "Ready to sail back to LILYCOVE\n"
	.string "CITY in HOENN?$"
SeviiOneIsland_Text_Cancel:
	.string "Take your time. I'll be right here!$"
