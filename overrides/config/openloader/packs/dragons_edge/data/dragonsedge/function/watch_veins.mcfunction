# Runs every tick, for the quest Follow the Vein. Players who have done it cost nothing.
execute as @a[advancements={dragonsedge:excavate_vein=false}] run function dragonsedge:count_vein
