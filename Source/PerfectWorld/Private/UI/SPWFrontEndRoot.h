#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldFrontEndHUD.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SCompoundWidget.h"
#include "Animation/CurveSequence.h"

class SBox;
class SPWAwakeningSigil;

/**
 * The root of the whole front end: a darkened scrim over the 3D scene and one
 * screen at a time (title, load, settings, creation, pause), plus the
 * save-slot chooser and a short notice at the bottom. The HUD owns it and tells
 * it which screen to show; it asks the HUD to do anything that touches the world.
 */
class SPWFrontEndRoot : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SPWFrontEndRoot) {}
        SLATE_ARGUMENT(TWeakObjectPtr<APerfectWorldFrontEndHUD>, Hud)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs);
    virtual void Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime) override;

    virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
    /** A click on an empty spot or a disabled button leaves keyboard focus where it was, never on the world behind. */
    virtual FReply OnMouseButtonDown(const FGeometry& MyGeometry, const FPointerEvent& MouseEvent) override;

    void ShowTitle();
    /** Opens the creation flow on a step, as PWUI::ECreationStep. */
    void ShowCreation(int32 Step);
    void ShowPause();
    void OpenSaveChooser();
    /** Removes every screen so the world shows through. A notice, if any, stays up. */
    void Hide();
    /** A short message near the bottom of the screen that clears itself. */
    void ShowToast(const FText& Message);

    /**
     * The short successful-start cue (about 450 ms; LL-04). Call it only once the new life is saved AND the player is placed
     * and the world already has input. It is an overlay that fades by itself: hit-test invisible, outside the accessibility
     * reading order, and nothing waits for it. Returns false (nothing shown) under reduced motion.
     */
    bool PlayStartAcknowledgement();
    bool IsStartAcknowledgementRunning() const;

private:
    enum class EScreen : uint8
    {
        None,
        Title,
        Load,
        Settings,
        Creation,
        Pause
    };

    void SetScreen(EScreen NewScreen, const TSharedRef<SWidget>& Content);
    void ShowLoad();
    void ShowSettings();
    void HandleNewGame();
    FText HandleStartLife();
    void OpenOverwriteChooser();
    void CloseOverwriteChooser();
    void BuildOverwriteChooser(int32 SelectedSlot = -1);

    TWeakObjectPtr<APerfectWorldFrontEndHUD> Hud;
    TSharedPtr<SBox> ScreenHolder;
    TSharedPtr<SBox> ChooserHolder;
    TSharedPtr<SPWAwakeningSigil> StartCue;
    TWeakPtr<SWidget> ChooserInvokingControl;
    TWeakPtr<SWidget> LastFocus;
    EScreen Screen = EScreen::None;
    bool bChooserOpen = false;
    FText ChooserStatus;
    FText Toast;
    int32 ToastSerial = 0;
    bool bSavingExistingLife = false;
    FCurveSequence PageTransition;
    FCurveHandle PageReveal;
};
