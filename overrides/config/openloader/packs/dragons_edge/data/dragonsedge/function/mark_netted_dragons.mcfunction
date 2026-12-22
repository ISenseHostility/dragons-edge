# Run when a player looks at a dragon caught in a net (advancement see_netted_dragon). Pulling a net off
# leaves nothing to tell a freed dragon from any other, so netted dragons are marked while they are caught,
# and the advancement free_netted_dragon looks for a marked dragon that is no longer in a net.
tag @e[type=#bookofdragons:dragons,distance=..128,tag=!dragonsedge.netted,nbt={IsCaughtByNet:1b}] add dragonsedge.netted
# Take the advancement back, so it can happen again with the next dragon.
advancement revoke @s only dragonsedge:see_netted_dragon
