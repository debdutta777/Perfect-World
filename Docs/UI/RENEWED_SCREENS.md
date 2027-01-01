# Renewed logo, start screens and creation screens

**30 December 2026 designed; 31 December 2026: U1, U2 and U3 are built and tested in the editor build; U4 is built and tested except for a controller-only walk. Nothing of this has run in a packaged game.** The owner called the current start screens, menu and trait page very bad and asked for a great interface and a logo. Pictures are in `Docs/UI/renewed/`. They are design pictures: only the title background is a real Unreal render, darkened by hand.

## Logo
A Kolkata half-round stained glass window sits on a waterline, and its reflection completes the circle: a perfect world. Seven panes above and seven below are the fourteen worlds. The Tower stands in the middle and passes through the ring. All shapes and letters are drawn by `Tools/Art/ui/logo.py`; no font or outside art is used. At 64 px and below use `logo_mark_small.svg`. Files: `Content/UIResources/Brand/`.

## Look, shared by every screen
- Dark teal glass panels with cut corners, thin brass edges, brass corner work, ivory text. It follows the owner's status window picture (`52_status_window.png`).
- Teal edge = selected or proposed. Brass = owned or main action. Colour is never the only sign: ranks also have numbers, the current step has a number and a label.
- Headings in one serif, everything else in Hind Siliguri. The serif is Tiro Bangla (SIL OFL, covers Bengali and Latin), approved by the owner; the pictures still show the Windows font they were drawn with.
- Wording, trait numbers, order of steps and input rules stay as in `UI_FRONTEND_SPEC.md`. Rules stay in the core; no rule maths in Slate.

## Screens
1. **Title:** live Mahakaran across the water behind the logo, one large Continue with the saved life's summary, the other choices in one row. New Life takes the large place when there is no save.
2. **Household:** five doorways; the chosen one is lit.
3. **Traits:** a seven-pane window, one pane for each trait group, fills as points are spent. Three large trait cards for the open group, a detail panel with before and after, all ranks, cost and Apply.
4. **Built in the same look without a picture:** starting backgrounds, Identity, Stream, Review.
5. **To design in the same look:** saved lives, Settings, pause menu, loading screen, status windows.

## Build order, one at a time, after Mahakaran can be walked
| Step | Done when |
|---|---|
| U1 Shared pieces in `PWStyle` and `PWWidgets`, logo, window icon | editor compile; existing UI automation passes |
| U2 Title, with the live scene behind it | screenshots at 1920x1080, 1280x720 and 150% text beside the design |
| U3 Traits | same screenshots; preview, refusal, undo and four-rank-4 tests pass |
| U4 Household, Identity, Stream, Review | same; whole creation done by keyboard only and controller only |
| U5 Settings, saved lives, pause, loading | same |
| U6 Status windows from `core/class-progress` moved to this look | same |

Narrow screens, large text, reduced motion, visible focus and long Bengali names must all keep working. The title scene must hold 60 fps.

## How it is built
- `Tools/Art/ui/export_ui.py` makes every picture from `screens.py` and `logo.py`: frames, diamonds, icons and corner work in `Content/UIResources/Look`, logo sizes and backdrops in `Content/UIResources/Brand`, the program icon and the splash picture.
- `PWStyle` holds colours, fonts and frame brushes. `PWPieces` holds the plate, picture, icon, rank diamond, step path and key hint. `SPWBackdrop` draws the picture behind the title; its `LiveScene` attribute is the place for a real 3D scene, which is not made yet.
- Look at it: `Scripts/pipeline/ui/look.ps1` walks the screens by pressing the real buttons (`ui_look` scenario) and takes a picture of each, in its own save folder.

## New Life (U3 and U4)
- **Frame:** `SPWCreationFlow` fills the window: the page's question, the path of six steps (beside the question from 1,660 units, above it below that), corner work and a dim render of ours for each step. Ctrl+Enter or RB goes on, since plain Enter belongs to the control that has focus.
- **Traits:** `SPWTraitWindow` took the place of the radar chart. The points of a group fill its pane; a pane opens its group by pointer, or with the arrows and Enter. A proposal is drawn as faint light, a refusal shakes the points. Its five pictures and all icons come from `Tools/Art/ui/creation_art.py`; an icon carries the stable ID of its trait.
- **Starting backgrounds:** the drawer also holds "Clear allocation", so the old "More" menu is gone. Its "Reset" gave the same points as Balanced Scholar and is not repeated.
- **Household:** the arrows go left and right along the doors, up and down where they are stacked (below 1,000 units). At Household Resources rank 0 the lit door is the children's home, in the same panel and with the same care as the others; the chosen household stays marked as remembered.
- **Review:** the first morning shows the lit door of the home in place of the seal.
- Look at it: `look.ps1 -Scenario ui_new_life -Step creation` goes from the title to the first moment of play, presses the real buttons, sends real keys for the ranks, and asks the core whether each change happened.
- **Focus:** a page opens with focus on the chosen door or stream, otherwise on its first control, by every way of changing page. A click on an empty spot or a disabled button leaves focus where it was.
- **Leaving:** Back to title asks first when anything was chosen, with "Stay" focused; an untouched character is left at once.
- **Limits:** a given or family name holds 40 characters and the note about the stream 240, counted as characters and not bytes, so Bengali has the same room as English. The core holds both limits and the screen reads them from it. A longer name in an older save still loads. Every keystroke of the note is kept.
- **Step path:** a tick means finished. Traits passed with points left keeps its number and is marked.
- **Trait panel:** the same height at all times in a wide window, with the refusal, cost and Apply at its foot. "Show all ranks" puts the list in place of the comparison. The page's scroll bar hangs in the margin, so nothing moves when it appears.
- To try it by hand: `D:\PWWork\ui_design\PLAY_NEW_MENU.cmd` on the work PC opens the built game in a 1600x900 window with its own saves.
- **School** (step 3, after Household and Traits because both decide it): `SPWSchoolPage` and `SPWSchoolPageDetails`, words in `PWSchoolWords`, values in `PerfectWorldSchoolViews.h` filled by the creator subsystem from the core. The character's five figures; filters; all twelve schools as cards (the wide ones add the travel time and the first strength in the record, so that one should be short and the best known); one school in full with its campus drawn by `SPWCampusPlan` from the core's plan. A state always has an icon and words: you can join, scholarship for you, not open to you. Pressing a card looks at it and, when it is open, chooses it; the arrow keys only look. Closed schools say what is missing. If changed traits close the chosen school, the choice stays, the page, the footer and the review say so, and Start Life is off until it is settled. Three layouts: cards in three columns from 1,440 units, one scrolling column beside the description below that, and a tighter one below 1,000.
- Not done: a controller-only walk of the whole of creation (single controller steps are covered by `PerfectWorld.CreationPause` and `PerfectWorld.Phase2`), and a packaged game.
