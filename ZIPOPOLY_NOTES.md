# Zipopoly game — notes for the nightly update

Read this whole file before changing anything. Every night at 1 AM (Denver) one improvement ships.
Carl decides the rules and the tiers. When unsure how something works in the real sport, don't guess:
build something else that night and add the question to "Open questions" below.

## Carl's game decisions (these override the rulebook where they differ)
- The neutral ("dead") zone in the game is 10 ft (bigger than the rulebook's 4 ft), on purpose.
- If both players are in the neutral zone at once, a tap battle (body check) decides the point.
- Players stay back by the back of the hallway, pop forward, run up, hit, and come back.
- Controls: PRO is the default (Carl asked for more skill, Dec 11): left-thumb joystick to move (double-tap dash), right-thumb swipe to hit (direction = aim, sideways = bank, down/tap = pop, slow long = sail, fast on a high ball = spike), timing ring + yellow hit-spot circle. EASY mode (auto-run, auto-pop, 5-button pick-a-side) must stay available as an option.
- Forgiveness (Dec 11, Carl said controls felt buggy): Auto-run ON by default (menu toggle) moves you to the hit spot when your thumb is off the stick; swipes buffer ~0.5 s and swing at the best moment; bigger reach (+0.6 ft) and timing window for human skill swings; sail needs a clearly slow, long swipe; a quick flick on the left side also hits. Don't make controls stricter again without asking Carl.
- Announcers (Dec 15): Chip Bounce (play-by-play) and Coach Rally (color). Carl said the browser voice sounded robotic, so every line is PRE-RECORDED with Piper neural voices (Ryan; LibriTTS speaker 42) by tools/announcer_build.py into voice/<who>/<pack>.mp3+json (common + one pack per player name). Lines live in the <script id="annlines"> JSON in index.html; the game hashes the caption text (FNV-1a) to find the clip, and unrecorded lines are captions only (never the robotic browser voice). When a NEW player is added or a summary/power changes: update voice/names.json and run `python3 tools/announcer_build.py --only Name` (setup steps are in the script header; ~1-2 min per player). Changing/adding catalog lines means a full rebuild (~45 min) — keep wording stable. Menu: Voice / Captions / Off. Lines come from game events (serves, spikes, sails, banks, aces, ceiling, body checks, powers, set/match point, streaks, nook ricochets, results). Not in tutorial/challenges/demo. Online: host sends lines to the guest.
- Taft (Dec 15): practice bot, NOT on the roster/ladder. 5'7", lefty, brown hair with highlights, really bad (extra whiffs). Tutorial + challenge dummy and 'Warm up vs Taft' on the menu.
- Serves vs people (Dec 15): computer servers pick slower legal serves when a person is receiving so serves are returnable.
- Shot counters: spike beats deep defenders, sail beats campers, bank makes everyone turn. Harder shots have smaller timing windows.
- Controls tutorial (Dec 11, Carl said the controls were confusing): 11 interactive steps on a real ball (move, dash, hit, aim, bank, pop, sail, spike, serve, power) with an animated thumb hint. Highlighted on the menu until finished. Keep it in sync if controls change.
- Online play (Dec 11): 'Play a friend online' makes a 4-letter room code. Supabase Realtime broadcast channel zipo:CODE (supabase.js is a vendored copy in the repo root, loaded on demand). The host runs the real sim and sends snapshots ~20/s; the guest sends joystick/swipe/tap/power messages and watches from the far end (mirrored camera). Guests see power effects as text only for now.
- Every computer player has a 'tell' (habit) shown as a Scouting line at match start.
- Trick-shot challenges (6, 10 balls each) with an online leaderboard (Supabase zipo_scores via zipo_score_add / zipo_score_top), instant replays of big moments (toggle in menu), and a Career screen (XP, levels, titles, ball-trail unlocks, head-to-head).
- Serves use the power meter and are fast; they take skill.
- Your player can miss: whiffs on fast balls (more for lower tiers), swinging at air, timing-based mishits.
- Hallway (from Carl's photos, Dec 11; replaces the earlier brick look): painted 16x8 cinder block, cream on top, charcoal on the bottom 4 ft, dark baseboard, brownish-gray carpet, 2x4 drop-ceiling tiles with flat fluorescent panels, brown double doors + EXIT sign at each end. A door nook in the middle on the +x side (6 ft wide, 3 ft deep) with a gray door + sidelight and a darker walk-off mat; the ball ricochets around in it and players can step into it.
- Players wear the clothes from their form — no jerseys or numbers. A small team-color wristband is fine.
- Tiers are set by Carl only. Never change a player's tier/rating without Carl saying so.
- Players with forms have custom powers and animations (Beckham kicks everything, Everett's Tuff Music, etc.). Don't remove or weaken them.
- Doubles mode: 2v2, partner sets and calls, no double hits, rotating serve.
- Ball feel (Dec 12): the ball spins as it travels, squashes on every impact (floor, walls, hits), kicks up a little carpet dust/wall puff, leaves fading scuff marks on the block walls, and ceiling hits shake loose tile dust. Bounce/wall sounds now scale with impact speed and have a carpet-thud / block-knock layer. Visual only: physics and rules unchanged.
- Pressure moments (Dec 13): at 4-4 or later the game calls SET POINT / MATCH POINT (or 'WIN BY 2' when tied) before the serve, shows a pulsing badge in the score bar, plays a soft heartbeat with a team-colored edge glow during those points, and calls 'Set/Match point saved!' when the other side wins it. Scoring rules unchanged.
- Hallway sound (Dec 15): ball sounds are placed where they happen (quieter and echoier at the far end, panned left/right) with a cinder-block hallway echo; players make soft carpet footfalls, swing swishes (spikes loudest) and landing thumps. Sound only: rules and physics unchanged.
- Medal ceremony (Dec 16): when a match ends (not online, challenges or tutorial), a ~6 s Olympic podium plays before the results: winners on the gold '1' step cheering with gold medals, the other side on the silver '2' step clapping with silver medals, confetti, a short fanfare and an 'OLYMPIC ZIPOPOLY' banner. Tap to skip; it keeps going dimmed behind the results panel. Visual only.
- Walkout intro (Dec 17): before the first serve of a match (not online, tutorial, challenges, demo or Taft) the camera flies down the hallway, then cuts to each player (opponents first, then you and your partner) striking a pose (double-biceps flex, point at the camera, arms-up cheer; Beckham juggles a kick-up) under a TV-style name card: rank, tier, height, hand and power. ~5 s singles, ~7 s doubles, tap anywhere to skip. Presentation only: rules, tiers and skills unchanged.
- Doubles calls (Dec 18): in doubles the teammate taking an incoming ball shouts MINE! in a speech bubble over their head (your partner shouts YOURS! when it's your ball), and a pop to your partner gets a SET! call. Short vocal blip, quieter for the far team. Not in singles, online, tutorial or challenges. Presentation only: who takes the ball, rules and skills unchanged.
- Olympic Tournament (Dec 19): menu mode, 8-player singles knockout (you + 7 random ranked players, seeded by rank: 1v8, 4v5, 3v6, 2v7). You play your matches (normal rules, your sets setting); other matches are decided by rank with some luck. Semifinal losers play a bronze medal match. No podium after QF/SF; the gold match gets the gold/silver ceremony, the bronze match a '3' step with a bronze medal (4th gets none). Bracket saved in localStorage. Tiers/ranks/skills unchanged.
- Computer players scout you (Dec 14): after 2+ winners of the same kind in the last 6 against them, they shift where they stand (spikes: move up; sails: stay deep, no camping; drives: back up; banks: guard the middle) and shade toward a side you keep winning on. 'SCOUTED!' call-out at your next serve; shown in end-of-match stats. Positioning only: rules, tiers and skill unchanged.

## Official Rulebook v2.0 (Carl's)
1. 75-ft hallway, ~10 ft ceiling, tennis ball. Goal: ball fully exits the opponent's end. Singles and doubles.
2. Middle neutral zone; goal line at each end; ball must stay in bounds (walls and lines).
3. Each team gets max 2 hits to return the ball. Singles: one player may use both. Doubles: each player one hit, no same player twice.
4. Ball may bounce; walls may be used on purpose. Players may enter and camp in the neutral zone after the serve.
5. No intentional contact/obstruction (game exception: the body-check tap battle). Clean single contacts; no catching or carrying.
6. Spikes/slams allowed. Singles: if the ball accidentally hits the player right after their first hit, they still have one hit left.
7. Serve: lowest-ranked player picks who serves first. Underhand. Must bounce exactly once on the server's side, then travel forward to the other side; walls OK after the bounce. Server in front of the goal line on serve = point to opponent. Serve stays until the serving team loses a point. Doubles: rotate servers in a consistent order.
8. Points: ball exits opponent's end; opponent fails to return within 2 hits; opponent violation; opponent touches the ceiling (any time = point to the other team); ball stops = point to the team that did NOT touch it last.
9. Sets to 5, win by 2; best of 3 sets.
10. Let/replay for outside interference or agreed unfair disruption.
11. Strategy: pop (set) then spike/drive; common shots: Pop, Spike, Sail.
12. No time limit between hits.

## Open questions for Carl
(Nightly runs add questions here and send them to Carl. Move them to "Answers" once he replies.)
- What does a "Sail" shot look like in real games? (high lob down the hallway? floor-skimming drive?)
- In real games, how often does the ball get hit off the side walls on purpose, and is there a favorite trick shot?
- Any trash talk lines, celebrations, or nicknames friends use that the game could show?
- In real games, does a serve that's never touched by the other side count as an "ace"? Is there a name you use for it?
- Does the real hallway get tennis-ball marks on the walls? Should the game keep scuffs for the whole match (a 'battle-scarred' hallway) instead of fading them after a few seconds?

- When it's 4-4 (win by 2), do you guys have a name for it, like "deuce"? And is there a name for winning a point when the other side had set/match point?
- When you keep hitting the same winning shot in real games, do your friends adjust (move up, stay deep, guard a side)? Which shot is hardest to adjust to?
- Is the real hallway loud and echoey when the ball smacks the walls? Should the game's echo be stronger or softer?
- After a real match, what do you guys do: handshake, trash talk, a trophy or prize, loser buys something? The game could show it after the medal ceremony.
- When you guys start a real match, is there a pregame routine (a handshake, a coin flip, a walk-out song, trash talk)? The new walkout intro could show it.
- In real doubles, what do you actually shout when you take the ball ('Mine!', 'Got it!', 'Ball!') and when you set your partner up? The game now shows MINE! / YOURS! / SET! bubbles and can use your real words.
- Do you guys ever run a real bracket/tournament night? If so, how are seeds picked, and is there a bronze match or a prize? The new Olympic Tournament mode could match it.

## Answers from Carl

## Nightly log
- 2026-12-11 (with Carl): Pro controls, shot types, AI tells, challenges + leaderboard, replays, career, Kade's player (Thundering Boom + gets better as the match goes on), hallway rebuilt from photos with the middle door nook.
- 2026-12-11 (Carl approved all disputes): Nathan B→A, Kade C→B, Everett C→B, Carter NR→D. Ranks (and so in-game skill) unchanged.
- 2026-12-10: (set up) Removed jerseys/numbers; players wear their requested clothes.
- 2026-12-11: Match stats: live rally counter in the score bar, "N-shot rally" + ACE! call-outs, and an end-of-match stats table (points by type, aces, perfect shots, spikes, longest rally, your whiffs).
- 2026-12-12: Ball juice: spin, squash & stretch on impacts, carpet dust and wall puffs, fading scuff marks on the walls, ceiling-tile dust, and impact-speed bounce/wall sounds (carpet thud, block knock).
- 2026-12-13: Pressure moments: SET POINT / MATCH POINT / WIN BY 2 call-outs, pulsing score-bar badge, heartbeat + edge glow on big points, 'point saved!' call-out.
- 2026-12-14: Smarter AI: computer players scout your favorite winning shot and side and reposition to take it away ('SCOUTED!' call-out, end-of-match line). Mix up your shots to beat them.
- 2026-12-15: Hallway sound: positional ball sounds (far end quieter + echoier, panned left/right), cinder-block echo, carpet footfalls, swing swishes and landing thumps.
- 2026-12-16: Olympic medal ceremony at the end of every match: gold/silver podium, medals, confetti, fanfare, banner with set scores (tap to skip).
- 2026-12-17: Walkout intro before every match: camera flies down the hallway, each player strikes a pose under a TV name card (rank, tier, height, hand, power); tap to skip.
- 2026-12-18: Doubles calls: teammates shout MINE! / YOURS! / SET! in speech bubbles over their heads, so you always know whose ball it is.
- 2026-12-19: Olympic Tournament mode: 8-player bracket seeded by rank (quarterfinals, semifinals, gold + bronze medal matches), saved between sessions, bronze podium ceremony.
