# Runs each time a player finishes off a raider from the back of a dragon, for the quest Death from Above.
# An advancement cannot count to five, so this one is taken back every time and the score does the counting.
advancement revoke @s only dragonsedge:raider_from_dragonback
execute if entity @s[advancements={dragonsedge:raiders_from_dragonback=true}] run return 0
scoreboard players add @s dragonsedge.raiders 1
title @s actionbar [{"text":"Raiders beaten from dragonback: "},{"score":{"name":"@s","objective":"dragonsedge.raiders"}},{"text":" of 5"}]
execute if score @s dragonsedge.raiders matches 5.. run advancement grant @s only dragonsedge:raiders_from_dragonback
