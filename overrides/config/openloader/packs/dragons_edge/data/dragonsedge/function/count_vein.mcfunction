# Ore Excavation leaves nothing to tell a vein it mined from ore mined by hand, except how fast it goes:
# a whole vein breaks within two ticks. The best pickaxe takes seven for a single ore, so three ores in two
# ticks are a vein. Only a server that stands still for about a second can make hand mining look like that.
scoreboard players set @s dragonsedge.vein.now 0
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.coal
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.iron
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.copper
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.gold
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.redstone
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.lapis
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.diamond
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.emerald
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_coal
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_iron
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_copper
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_gold
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_redstone
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_lapis
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_diamond
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.deep_emerald
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.nether_gold
scoreboard players operation @s dragonsedge.vein.now += @s dragonsedge.vein.quartz
# How many broke in this tick, and how many in this one and the last together.
scoreboard players operation @s dragonsedge.vein.broken = @s dragonsedge.vein.now
scoreboard players operation @s dragonsedge.vein.broken -= @s dragonsedge.vein.before
scoreboard players operation @s dragonsedge.vein.before = @s dragonsedge.vein.now
scoreboard players operation @s dragonsedge.vein.last += @s dragonsedge.vein.broken
execute if score @s dragonsedge.vein.last matches 3.. run advancement grant @s only dragonsedge:excavate_vein
scoreboard players operation @s dragonsedge.vein.last = @s dragonsedge.vein.broken
