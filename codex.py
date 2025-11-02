CODEX_ENTRIES = [
    { "type": "header", "text": "--- OBJECTIVE ---" },
    { "type": "entry", "title": "Goal", "description": "(Although this is just a color block game) Collect all the cheese to get enough score... and don't get caught! Oh, and the exit only opens when you're done eating (a.k.a. buffet finished)." },
    { "type": "spacer", },

    { "type": "header", "text": "--- MAP DIY (A FEATURE!) ---" },
    { "type": "entry", "title": "!!! Press 1-4 to Start !!!", "description": "You can press the 1, 2, 3, or 4 keys (on the main menu or in this codex) to directly start a level." },
    { "type": "entry", "title": "Create Your Own Maps!", "description": "If you feel a map is too ugly, too hard, or too simple... that's a feature! You can modify the 'mapX.txt' files in the 'map/' folder to complete your own map DIY. (Draw the map you've always wanted! The freedom is extremely high! Use your imagination!). (P.S. Currently, Map 4 is a super open map with few obstacles. You can DIY on this basis!)" },
    { "type": "spacer", },

    { "type": "header", "text": "--- CONTROLS ---" },
    { "type": "entry", "title": "Arrow Keys", "description": "Use for smooth movement." },
    { "type": "entry", "title": "Spacebar", "description": "Toggles doors open or closed AND use Portals." },
    { "type": "entry", "title": "TAB", "description": "Pause the game and open this Codex." },
    { "type": "entry", "title": "Enter", "description": "Start game / Resume / Next Level." },
    { "type": "entry", "title": "F5", "description": "Instantly restart the level. (The 'I messed up' button)" },
    { "type": "entry", "title": "ESC", "description": "Return to Main Menu or Quit." },
    { "type": "entry", "title": "Other Keys (j, k, ...)", "description": "These keys are undefined. (It's best not to press them... or there will be a mysterious punishment!)" },
    { "type": "spacer", },

    { "type": "header", "text": "--- ITEMS & CHARACTERS ---" },
    { "type": "color_entry", "title": "The Mouse (You)", "color_name": "WHITE", "description": "That's you. Fast, nimble, and very hungry." },
    { "type": "color_entry", "title": "Adrenaline Buffs", "color_name": "PLAYER_COLOR_BUFF", "description": "Your color changes when gaining a proximity speed boost. 'Tense' (+1 Speed) when the cat is near (10 steps), 'Limit!!' (+3 Speed) when it's dangerously close (5 steps)." },
    { "type": "color_entry", "title": "The Cat (AI)", "color_name": "RED", "description": "A smart hunter. It uses a pathfinding algorithm to find the shortest path to you. (Don't get caught!)" },
    { "type": "color_entry", "title": "Door", "color_name": "PURPLE", "description": "A purple barrier. Use Spacebar to toggle it. An open door is half-transparent and won't block you (or the cat!)." },
    { "type":"color_entry", "title": "Mouse Hole (H)", "color_name": "MOUSE_HOLE_COLOR", "description": "A player-only shortcut. You can pass through it, but the AI's pathfinding sees it as a solid wall. (AI: 'How did he do that?')" },
    { "type": "color_entry", "title": "Teleportal (1, a)", "color_name": "PORTAL_IN_COLOR", "description": "A one-way teleporter. Step on the bright (Entry) portal and press SPACE to instantly teleport to the linked (Exit). The AI also sees the entry as a wall. (AI: 'Another wall.')" },
    { "type": "spacer", },
    
    { "type": "header", "text": "--- CHEESE BUFFS ---" },
    { "type": "color_entry", "title": "Basic Cheese", "color_name": "YELLOW", "description": "The standard. Provides score." },
    { "type": "color_entry", "title": "Yummy Cheese", "color_name": "LIGHT_ORANGE", "description": "Provides extra score. (No other effects, just enjoy it)." },
    
    { "type": "header", "text": "--- PLAYER BUFFS ---" },
    { "type": "color_entry", "title": "Speed Cheese", "color_name": "CYAN_SPEED", "description": "Grants +1 Base Speed. This bonus is DOUBLED during 'Tense' or 'Limit!!' adrenaline rushes." },
    { "type": "color_entry", "title": "Ghost Cheese", "color_name": "GHOST_WHITE", "description": "For 1.5 seconds, you are a ghost. You can pass directly through walls! (Use it wisely! And don't fly outside the map... that might become a permanent buff!)" },

    
    { "type": "color_entry", "title": "Invisibility Cheese", "color_name": "GOLD_INVISIBILITY", "description": "For 6 seconds, you become semi-transparent. The Cat completely loses track of you and wanders aimlessly." },
    { "type": "color_entry", "title": "Pathfinder Cheese", "color_name": "LIGHT_GREEN_PATH", "description": "For 10 seconds, the shortest path to the *next* cheese is drawn on the ground." },
    { "type":"color_entry", "title": "Power Cheese", "color_name": "POWER_PINK", "description": "The Cat starts to fear you and its behavior becomes erratic (it might even flee). During this time, you grow larger and touching the cat will NOT kill you. (But don't try to chase it... it'll know you're bluffing when the time is up!)" },

    { "type": "header", "text": "--- AI DEBUFFS ---" },
    { "type": "color_entry", "title": "Freeze Cheese", "color_name": "LIGHT_BLUE_FREEZE", "description": "Freezes the Cat in place for 3.5 seconds. (A sitting duck.)" },
    { "type": "color_entry", "title": "Gravity Cheese", "color_name": "PURPLE_GRAVITY", "description": "For 12 seconds, the Cat's speed (both Hunting and Wandering) is reduced by 1." },
    { "type": "color_entry", "title": "Clone Cheese", "color_name": "DARK_GREEN_CLONE", "description": "For 8 seconds, you become semi-transparent. The Cat is tricked into hunting a randomly spawned pure white Clone. (If the cat catches it, the Clone respawns elsewhere!)" }
]