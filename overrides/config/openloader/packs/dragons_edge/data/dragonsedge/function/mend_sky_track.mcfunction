# Run when a player is inside a sky track (advancement near_sky_track). One of Draggle-Tail Utils' two sky
# tracks, skyTrack2, cannot be won properly: its start rings have no prize, and they expect 12 and 22 rings
# where the track has 10, so flying it from one end to the other never counts. This gives them the right
# number, the third racing table and a time limit of 15 seconds, and lets the track vanish once won, as the
# other tracks do. It also mends tracks that were built before the pack had this fix.
execute as @e[type=ssrr:racing_ring,distance=..256,nbt={TrackID:"skyTrack2",isStart:1b,LootTableID:""}] run data merge entity @s {LootTableID:"draggletailutils:racing/racing_loot_t3",winTicks:300,destroyOnWin:1b,maxRings:10}
# Take the advancement back, so it can happen again at the next track.
advancement revoke @s only dragonsedge:near_sky_track
