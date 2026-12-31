#pragma once

#include "CoreMinimal.h"
#include "Framework/SlateDelegates.h"
#include "UI/PWDelegates.h"
#include "UI/TitleR5Model.h"
#include "Widgets/SCompoundWidget.h"
#include "Animation/CurveSequence.h"

class SWidgetSwitcher;
class UPerfectWorldCharacterCreatorSubsystem;

namespace PWUI
{
enum class EButtonKind : uint8;
}

class SPWTitleScreen : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SPWTitleScreen) : _Saves(nullptr) {}
        SLATE_EVENT(FSimpleDelegate, OnNewGame)
        SLATE_EVENT(FPWTryDelegate, OnContinue)
        /** Opens the separate Load screen. Used when OnLoadSlot is not bound. */
        SLATE_EVENT(FSimpleDelegate, OnLoad)
        /** When bound, Load lists the saved lives on the title itself and loads the chosen slot (empty text on success). */
        SLATE_EVENT(FPWSlotDelegate, OnLoadSlot)
        SLATE_EVENT(FSimpleDelegate, OnSettings)
        SLATE_EVENT(FSimpleDelegate, OnQuit)
        /** Test seam: the saves to show instead of reading the slots from disk. Copied; may be freed afterwards. */
        SLATE_ARGUMENT(const PWTitleR5::FTitleSaves*, Saves)
    SLATE_END_ARGS()

    /**
     * Where everything goes at one logical window size (units are Slate units, after UI scaling). Wide windows have the logo
     * in the sky, one large action and the other choices in a row below it. A window too small for that has the same controls
     * in one scrolling column. Ornament goes first: the corner work is dropped and the logo shrinks before any control does.
     */
    struct FLayout
    {
        /** Free space kept at the left and right. */
        float LeftPad = 64.0f;
        /** The width of the large action, and of every control in the column. */
        float MenuWidth = 560.0f;
        /** The choices stand in one row, over the picture. */
        bool bWide = true;
        /** Height of the logo picture, which includes the room for its shadow. */
        float LogoHeight = 443.0f;
        bool bCorners = true;
        float CornerSize = 110.0f;
        /** The width of the saved lives and credits panel. */
        float PanelWidth = 860.0f;
        /** Short windows join a save summary's lines in pairs; the page scrolls if even that is too tall. */
        bool bCompactSummary = false;
    };
    static FLayout ComputeLayout(float Width, float Height);

    /** Overrides the logical window size the layout uses (for tests); zero or less goes back to the real geometry. */
    void SetSpaceForTest(float Width, float Height);

    void Construct(const FArguments& InArgs, UPerfectWorldCharacterCreatorSubsystem* InCreator);
    virtual void Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime) override;
    virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;

    /** The saves this screen is showing, newest first. */
    const PWTitleR5::FTitleSaves& GetSaves() const { return Saves; }
    /** 0 the menu, 1 credits, 2 the saved lives. */
    int32 GetActiveView() const { return ActiveView; }
    /** The widget whose first focusable child takes focus when the menu opens; null once it is gone. */
    /** Puts focus where the menu starts: Continue, or Load when the newest save is damaged but another can load. */
    void FocusMenu();
    TSharedPtr<SWidget> GetMainFocusTarget() const { return MainFocusTarget.Pin(); }

private:
    enum EView : int32 { ViewMain = 0, ViewCredits = 1, ViewSaves = 2 };

    FReply ShowCredits();
    FReply ShowSaves();
    FReply ShowMain();
    FReply SwitchView(int32 View, const TWeakPtr<SWidget>& Focus);
    FLayout CurrentLayout() const;
    TSharedRef<SWidget> MakeWord(const FText& Label, FOnClicked Click, bool bEnabled = true);
    TSharedRef<SWidget> MakePrimary(FOnClicked Click);
    TSharedRef<SWidget> MakeNotes();
    TSharedRef<SWidget> MakeBack();
    /** A titled panel in the middle of the screen, for the views behind the menu. */
    TSharedRef<SWidget> MakeSheet(const FText& Heading, const FText& Introduction, TSharedRef<SWidget> Body, TSharedRef<SWidget> Back);
    TSharedRef<SWidget> BuildMainView();
    TSharedRef<SWidget> BuildCreditsView();
    TSharedRef<SWidget> BuildSavesView();
    TSharedRef<SWidget> BuildSaveCard(const PWTitleR5::FSlotSummary& Summary);

    FPWTryDelegate OnContinue;
    FSimpleDelegate OnNewGame;
    FSimpleDelegate OnLoad;
    FPWSlotDelegate OnLoadSlot;
    FSimpleDelegate OnSettings;
    FSimpleDelegate OnQuit;
    PWTitleR5::FTitleSaves Saves;
    TSharedPtr<SWidgetSwitcher> ViewSwitcher;
    TWeakPtr<SWidget> MainFocusTarget;
    TWeakPtr<SWidget> CreditsFocusTarget;
    TWeakPtr<SWidget> SavesFocusTarget;
    FText Status;
    FText LoadStatus;
    int32 ActiveView = ViewMain;
    FVector2D SpaceForTest = FVector2D::ZeroVector;
    FCurveSequence PageTransition;
    FCurveHandle PageReveal;
};
