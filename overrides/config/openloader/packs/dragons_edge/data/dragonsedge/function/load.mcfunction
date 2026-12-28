# Run when the world opens, and after /reload. The game counts every ore a player breaks in these; vein mining
# counts too. watch_veins reads them.
scoreboard objectives add dragonsedge.vein.coal minecraft.mined:minecraft.coal_ore
scoreboard objectives add dragonsedge.vein.iron minecraft.mined:minecraft.iron_ore
scoreboard objectives add dragonsedge.vein.copper minecraft.mined:minecraft.copper_ore
scoreboard objectives add dragonsedge.vein.gold minecraft.mined:minecraft.gold_ore
scoreboard objectives add dragonsedge.vein.redstone minecraft.mined:minecraft.redstone_ore
scoreboard objectives add dragonsedge.vein.lapis minecraft.mined:minecraft.lapis_ore
scoreboard objectives add dragonsedge.vein.diamond minecraft.mined:minecraft.diamond_ore
scoreboard objectives add dragonsedge.vein.emerald minecraft.mined:minecraft.emerald_ore
scoreboard objectives add dragonsedge.vein.deep_coal minecraft.mined:minecraft.deepslate_coal_ore
scoreboard objectives add dragonsedge.vein.deep_iron minecraft.mined:minecraft.deepslate_iron_ore
scoreboard objectives add dragonsedge.vein.deep_copper minecraft.mined:minecraft.deepslate_copper_ore
scoreboard objectives add dragonsedge.vein.deep_gold minecraft.mined:minecraft.deepslate_gold_ore
scoreboard objectives add dragonsedge.vein.deep_redstone minecraft.mined:minecraft.deepslate_redstone_ore
scoreboard objectives add dragonsedge.vein.deep_lapis minecraft.mined:minecraft.deepslate_lapis_ore
scoreboard objectives add dragonsedge.vein.deep_diamond minecraft.mined:minecraft.deepslate_diamond_ore
scoreboard objectives add dragonsedge.vein.deep_emerald minecraft.mined:minecraft.deepslate_emerald_ore
scoreboard objectives add dragonsedge.vein.nether_gold minecraft.mined:minecraft.nether_gold_ore
scoreboard objectives add dragonsedge.vein.quartz minecraft.mined:minecraft.nether_quartz_ore
scoreboard objectives add dragonsedge.vein.now dummy
scoreboard objectives add dragonsedge.vein.before dummy
scoreboard objectives add dragonsedge.vein.broken dummy
scoreboard objectives add dragonsedge.vein.last dummy
# How many raiders a player has beaten from the back of a dragon. count_dragonback_raider adds to it.
scoreboard objectives add dragonsedge.raiders dummy
