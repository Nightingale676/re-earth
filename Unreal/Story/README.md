# New Dawn: The Last Signal

Year: 2050. Place: a former Indian climate-research outpost overlooking New Dawn valley.

The engineer wakes in the abandoned outpost. ECHO reconstructs a radio transmission from Meera, a community coordinator accompanying families who hope to return. The valley must support safe water, a reliable food cold chain, and a living native greenbelt before it can be a home again.

The recommended chapter order follows the actual systems: restore the solar microgrid so irrigation and food storage remain supplied through cloud; use that power to retain rainwater while protecting shops; clear the habitat restoration patch. Exploration and repair order remain free. Existing checkpoint flags determine the chapter, route and world dressing, so completed repairs are respected.

## Playable story beats

- Three-page opening briefing. Enter advances; N skips/closes it.
- A short returning-player briefing when completed repairs are loaded.
- Persistent current chapter and objective. Yellow map route points to that objective.
- Authored radio responses from Meera/ECHO after individual repairs.
- N journal with the mission context; H remains the separate trained AI advice feature.
- Damaged props visible before their repair; lights, native planting and a welcome banner revealed after corresponding milestones.
- Final transmission after all three repairs, followed by continued free exploration.

Narrative dialogue is authored fiction. ECHO's trained environmental hint classifier remains a separate system; story lines are not presented as language-model output. There are no voiced or animated survivor NPCs in this slice.

Source content: new_dawn.json. Blueprint authoring: Scripts/build_campaign.py, Scripts/story_geometry.py and Scripts/integrate_campaign_hud.py. Tests: Scripts/validate_campaign.py. Saved-game schema is unchanged; chapter and world state are derived from the existing repair completion flags.
