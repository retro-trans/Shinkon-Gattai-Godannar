# Movies

SFD.AFS holds four clips. None had subtitles. The patch leaves the video alone and draws each cue with the game's own font
into the decoded picture just before it is shown (`tools/movsub.py`, cues in `work/translation/en/subtitles/movies.txt`).

| Clip | What it is | Length read | Cues | Seen in game |
| --- | --- | --- | --- | --- |
| op.sfd | opening song | whole clip | 9 | start, every change, end, clears on the title screen |
| rb00.sfd | Godannar launches | whole clip | 4 | all four, clears before the battle |
| rb01.sfd | both machines launch | whole clip | 4 | all four (clip swapped into the stage 1 launch for the test) |
| rb02.sfd | combination | whole clip | 4 | all four (same test method) |

Skipping with START ends the clip and its subtitles together. There is no pause during clips. The cue follows the frame number, so it cannot drift.

Heard by speech recognition and checked against the picture. Uncertain: rb02 "Dannar, on!" and "Revolver, open!" (recognised the same way twice, but not confirmed by a written source).
