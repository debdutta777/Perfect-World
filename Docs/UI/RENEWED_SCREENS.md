# Renewed logo, start screens and creation screens

**30 December 2026. Designed, not built.** The owner called the current start screens, menu and trait page very bad and asked for a great interface and a logo. Pictures are in `Docs/UI/renewed/`. They are design pictures: only the title background is a real Unreal render, darkened by hand.

## Logo
A Kolkata half-round stained glass window sits on a waterline, and its reflection completes the circle: a perfect world. Seven panes above and seven below are the fourteen worlds. The Tower stands in the middle and passes through the ring. All shapes and letters are drawn by `Tools/Art/ui/logo.py`; no font or outside art is used. At 64 px and below use `logo_mark_small.svg`. Files: `Content/UIResources/Brand/`.

## Look, shared by every screen
- Dark teal glass panels with cut corners, thin brass edges, brass corner work, ivory text. It follows the owner's status window picture (`52_status_window.png`).
- Teal edge = selected or proposed. Brass = owned or main action. Colour is never the only sign: ranks also have numbers, the current step has a number and a label.
- Headings in one serif, everything else in Hind Siliguri. The serif is not chosen: the pictures use a Windows font that must not ship. Proposal: Tiro Bangla (SIL OFL, covers Bengali and Latin), waiting for the owner's yes to download.
- Wording, trait numbers, order of steps and input rules stay as in `UI_FRONTEND_SPEC.md`. Rules stay in the core; no rule maths in Slate.

## Screens
1. **Title:** live Mahakaran across the water behind the logo, one large Continue with the saved life's summary, the other choices in one row. New Life takes the large place when there is no save.
2. **Household:** five doorways; the chosen one is lit.
3. **Traits:** a seven-pane window, one pane for each trait group, fills as points are spent. Three large trait cards for the open group, a detail panel with before and after, all ranks, cost and Apply.
4. **To design in the same look:** starting backgrounds, Identity, Stream, Review, saved lives, Settings, pause menu, loading screen, status windows.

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
