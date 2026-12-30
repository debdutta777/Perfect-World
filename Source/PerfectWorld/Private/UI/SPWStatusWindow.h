#pragma once

#include "CoreMinimal.h"
#include "Animation/CurveSequence.h"
#include "UI/PWStatusModel.h"
#include "Widgets/DeclarativeSyntaxSupport.h"
#include "Widgets/SCompoundWidget.h"

class SBox;
class SScrollBox;

/**
 * The status windows (order SP-7a, the windows only; Docs/CLASSES_AND_STATUS.md section 6): Status, Class, Skills and
 * Equipment, the class offer with its cards, and the level-up notice. A TEST VIEW of an invented person, opened by
 * -PWStatusDemo or by "Test: status windows" on the title. It saves nothing and touches no life.
 *
 * SIZE. The page lays itself out in units that are never smaller than one screen pixel, times the text size (100, 125 or
 * 150%), so 15 is never less than 15 pixels: 853x480 is one narrow page, 1920x1080 has three columns, and 1280x720 at 150%
 * is the same page as 853x480 at 100%.
 *
 * MOVING. Everything that can be chosen is a stop on a grid of columns and rows. Arrows, WASD, D-pad and left stick walk the
 * grid; Enter, Space or A chooses; Q/E or LB/RB turn the page; Z or X goes one step back; Escape or B closes. The mouse
 * uses the same buttons. The line at the foot says what the present stop means.
 */
class SPWStatusWindow : public SCompoundWidget
{
public:
    enum class EPage : uint8
    {
        Status,
        Class,
        Skills,
        Equipment,
        Count
    };
    enum class EOverlay : uint8
    {
        None,
        Confirm,
        AllClasses,
        LevelUp,
        Options
    };
    enum class EMoved : uint8
    {
        Up,
        Down,
        Left,
        Right
    };

    SLATE_BEGIN_ARGS(SPWStatusWindow) : _Content(nullptr), _TextScale(1.0f), _SpaceForTest(FVector2D::ZeroVector) {}
        SLATE_ARGUMENT(const PerfectWorld::ContentDb*, Content)
        SLATE_ARGUMENT(float, TextScale)
        /** Test seam: the pixels to lay out for, instead of the real ones. */
        SLATE_ARGUMENT(FVector2D, SpaceForTest)
        SLATE_EVENT(FSimpleDelegate, OnClose)
    SLATE_END_ARGS()

    virtual ~SPWStatusWindow() override;
    void Construct(const FArguments& InArgs);
    virtual void Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime) override;
    virtual bool SupportsKeyboardFocus() const override { return true; }
    virtual FReply OnPreviewKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
    virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
    virtual FReply OnAnalogValueChanged(const FGeometry& MyGeometry, const FAnalogInputEvent& InAnalogEvent) override;
    virtual void OnFocusChanging(const FWeakWidgetPath& PreviousFocusPath, const FWidgetPath& NewWidgetPath, const FFocusEvent& InFocusEvent) override;

    /** The window that is on screen now, if any (acceptance scenario). */
    static TSharedPtr<SPWStatusWindow> GetLive();

    PWStatus::FModel& GetModel() { return Model; }
    EPage GetPage() const { return Page; }
    EOverlay GetOverlay() const { return Overlay; }
    bool IsOfferShown() const { return Model.IsOfferOpen(); }
    FName GetStop() const { return CurrentStop; }
    TArray<FName> GetStops() const;
    bool IsStopFocused() const;
    FVector2D GetLogicalSize() const { return Logical; }
    bool IsCompact() const { return Mode != EMode::Wide; }
    float GetTextScale() const { return TextScale; }
    bool IsGamepadLast() const { return bGamepad; }
    /** True once the opening and page motions have ended. */
    bool IsStill() const;

    void SetMoment(PWStatus::EMoment Moment);
    void SetTextScale(float Scale);
    void OpenPage(EPage NewPage);
    void OpenOverlay(EOverlay NewOverlay);
    void CloseOverlay();
    /** Clears the sample's next floor and shows the notice when a level came of it. */
    void ShowLevelUp();
    bool Move(EMoved Way);
    /** Presses the present stop, as Enter, A or the mouse would. */
    bool Press();
    void StandOnForTest(FName StopTag) { Focus(StopTag); }

    /** How the space is used: Wide has columns, Narrow is 853x480, Small is large text on a small screen. */
    enum class EMode : uint8
    {
        Wide,
        Narrow,
        Small
    };
    static EMode ModeFor(const FVector2D& LogicalSize);
    /** Units for this many pixels at the project's own scale and this text size. */
    static FVector2D LogicalFor(const FVector2D& Pixels, float LayoutScale, float TextScale);

private:
    enum class ELook : uint8
    {
        /** A quiet line of a list. */
        Row,
        /** A thin outline. */
        Outline,
        /** The one amber call to action. */
        Primary,
        /** Draws nothing itself. */
        Bare
    };
    struct FStop
    {
        FName Tag;
        int32 Column = 0;
        int32 Row = 0;
        FText Help;
        TWeakPtr<SWidget> Button;
        TFunction<void()> Do;
    };

    // Building (SPWStatusWindow.cpp, SPWStatusPages.cpp, SPWStatusOffer.cpp).
    void Rebuild(FName Focus = NAME_None);
    TSharedRef<SWidget> BuildPage();
    TSharedRef<SWidget> BuildHeader();
    TSharedRef<SWidget> BuildFoot();
    TSharedRef<SWidget> BuildBody();
    TSharedRef<SWidget> BuildStatus();
    TSharedRef<SWidget> BuildClass();
    TSharedRef<SWidget> BuildSkills();
    TSharedRef<SWidget> BuildEquipment();
    TSharedRef<SWidget> BuildOffer();
    TSharedRef<SWidget> BuildOfferCard(const PWStatus::FOfferCard& Card, int32 Index, int32 Count);
    TSharedRef<SWidget> BuildOverlay();
    TSharedRef<SWidget> BuildConfirm();
    TSharedRef<SWidget> BuildAllClasses();
    TSharedRef<SWidget> BuildLevelUp();
    TSharedRef<SWidget> BuildOptions();
    void BuildSkillDetail();
    void BuildGearDetail();
    TSharedRef<SWidget> Person(bool bLarge);
    TSharedRef<SWidget> LevelBlock();
    TSharedRef<SWidget> GradeBlock(float Size);
    TSharedRef<SWidget> DimensionList(int32 Column);
    TSharedRef<SWidget> DimensionShape(float Size);
    TSharedRef<SWidget> TodayBlock();
    TSharedRef<SWidget> TowerBlock();
    TSharedRef<SWidget> GiftBlock();
    TSharedRef<SWidget> ClassWords();
    TSharedRef<SWidget> RoadList();
    TSharedRef<SWidget> NoClassYet();

    TSharedRef<SWidget> MakeStop(FName StopTag, int32 Column, int32 Row, const TSharedRef<SWidget>& Content, TFunction<void()> Do, ELook Look,
                                 const FText& Help = FText::GetEmpty(), const FMargin& Padding = FMargin(14.0f, 7.0f), TAttribute<bool> Chosen = false);
    TSharedRef<SWidget> MakeWordStop(FName StopTag, int32 Column, int32 Row, const FText& Words, TFunction<void()> Do, ELook Look, const FText& Help = FText::GetEmpty());
    TSharedRef<SWidget> Scrolling(const TSharedRef<SWidget>& Content);
    TSharedRef<SWidget> KeyCap(const TAttribute<FText>& Key) const;
    TSharedRef<SWidget> Hint(const TCHAR* Keyboard, const TCHAR* Gamepad, const FText& Words, TFunction<void()> Do);

    // Moving.
    const FStop* FindStop(FName StopTag) const;
    void Focus(FName StopTag);
    void Landed(FName StopTag);
    void ScrollBy(float Units);
    bool IsStopHere(FName StopTag) const { return CurrentStop == StopTag; }
    void Back();
    void TurnPage(int32 Steps);
    void Say(const FText& Words) { Notice = Words; }
    FText FootLine() const;
    float Reveal() const;
    float Sewing() const;

    PWStatus::FModel Model;
    FSimpleDelegate OnClose;
    TSharedPtr<SBox> PageHolder;
    TSharedPtr<SBox> BodyHolder;
    TSharedPtr<SBox> OverlayHolder;
    TSharedPtr<SBox> DetailHolder;
    TArray<TWeakPtr<SScrollBox>> Scrolls;
    TArray<TWeakPtr<SScrollBox>> OverlayScrolls;
    TArray<FStop> PageStops;
    TArray<FStop> OverlayStops;
    TMap<uint8, FName> LastStop;
    FName CurrentStop;
    FName StopUnderOverlay;
    FName WantedFocus;
    FText Notice;
    FString Considered;
    FString ChosenSkill;
    FName ChosenGear;
    PWStatus::FLevelUp LevelUp;
    FVector2D SpaceForTest = FVector2D::ZeroVector;
    FVector2D Logical = FVector2D(1280.0, 720.0);
    float TextScale = 1.0f;
    float LayoutScale = 1.0f;
    EMode Mode = EMode::Wide;
    EPage Page = EPage::Status;
    EOverlay Overlay = EOverlay::None;
    bool bBuildingOverlay = false;
    bool bGamepad = false;
    bool bFromAllClasses = false;
    FCurveSequence Opening;
    FCurveHandle OpeningPage;
    FCurveHandle OpeningThread;
    FCurveSequence Turning;
    FCurveHandle TurningPage;
    FCurveSequence Tying;
    FCurveHandle TyingThread;
};
