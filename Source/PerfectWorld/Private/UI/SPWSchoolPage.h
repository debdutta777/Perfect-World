#pragma once

#include "CoreMinimal.h"
#include "Animation/CurveSequence.h"
#include "Layout/Geometry.h"
#include "PerfectWorldSchoolViews.h"
#include "UI/PWDelegates.h"
#include "Widgets/SCompoundWidget.h"

class FPWCreationModel;
class SBox;
class SVerticalBox;

/** Which schools the list shows. */
enum class EPWSchoolFilter : uint8
{
    All,
    Open,
    Scholarship,
    Government,
    Private
};

/**
 * The school page of New Life (Docs/SCHOOLS.md, Docs/UI/RENEWED_SCREENS.md): the character's own figures, all twelve schools with
 * their answers, and one school in full with its campus drawn from the core's plan. Pressing a card looks at the school and, when it
 * is open, chooses it; the arrow keys only look. A school that closed because the traits changed stays chosen and says so.
 */
class SPWSchoolPage : public SCompoundWidget
{
public:
    SLATE_BEGIN_ARGS(SPWSchoolPage) {}
        /** The whole flow's size, which decides between three layouts. */
        SLATE_ATTRIBUTE(FVector2D, FlowSize)
        /** Where the scrolling region stands on the screen: the list keeps beside a long description. */
        SLATE_ATTRIBUTE(FGeometry, Viewport)
        SLATE_EVENT(FSimpleDelegate, OnFocusFooter)
        /** Asked to bring a part of the page to the top of the scrolling region. */
        SLATE_EVENT(FPWWidgetDelegate, OnReveal)
    SLATE_END_ARGS()

    void Construct(const FArguments& InArgs, const TSharedRef<FPWCreationModel>& InModel);
    virtual void Tick(const FGeometry& AllottedGeometry, double InCurrentTime, float InDeltaTime) override;
    virtual FReply OnKeyDown(const FGeometry& MyGeometry, const FKeyEvent& InKeyEvent) override;
    virtual FNavigationReply OnNavigation(const FGeometry&, const FNavigationEvent&) override;

    /** Reads the answers again after anything changed, and shows the chosen school when the page opens. */
    void Open();
    /** F6: filters, schools, the school's own button, footer. */
    void FocusRegion(bool bReverse, bool bFromFooter = false);
    /** The card to focus when the page opens: the chosen school's, or the one being looked at. */
    TSharedPtr<SWidget> GetChosenCard() const;
    /** What the page opens on: the card, or the way out when the chosen school has closed. */
    TSharedPtr<SWidget> GetFirstFocus() const;

    FName GetLookingAt() const { return LookingAt; }
    void LookAt(FName Id);
    void SetFilter(EPWSchoolFilter InFilter);

private:
    enum class ELayout : uint8 { Wide, Narrow, Compact };

    ELayout LayoutNow() const;
    /** Rebuilds what depends on the answers or the size, keeping focus where it was. */
    void Rebuild();
    void FillList();
    void FillDetails();
    void Press(FName Id);
    bool Passes(const FPWSchoolView& School) const;
    const FPWSchoolView* Looked() const;
    int32 FocusedCard() const;
    /** The card or button an arrow leads to from the one that has focus; null leaves it to Slate. */
    TSharedPtr<SWidget> StepFrom(EUINavigation Direction) const;

    TSharedRef<SWidget> BuildFigures();
    TSharedRef<SWidget> BuildFilters();
    TSharedRef<SWidget> BuildNotice();
    TSharedRef<SWidget> BuildCard(int32 Index);
    TSharedRef<SWidget> BuildHeader(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildVerdict(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildWaysIn(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildCampus(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildCharacter(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildDay(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildFacilities(const FPWSchoolView& School);
    TSharedRef<SWidget> BuildUniform(const FPWSchoolView& School);

    TSharedPtr<FPWCreationModel> Model;
    TSharedPtr<SVerticalBox> Root;
    TSharedPtr<SBox> ListBox, DetailBox;
    TSharedPtr<SWidget> Split;
    TArray<TSharedPtr<SWidget>> Filters;
    /** One for each school, in list order; a filter only takes cards out of the list. */
    TArray<TSharedPtr<SWidget>> Cards;
    /** The indices of the cards now shown, in order. */
    TArray<int32> Shown;
    TSharedPtr<SWidget> ChooseButton;
    /** "Show schools open to you", in the notice. */
    TSharedPtr<SWidget> ShowOpenButton;
    FCurveSequence DetailTransition;
    FCurveHandle DetailReveal;
    TAttribute<FVector2D> FlowSize;
    TAttribute<FGeometry> Viewport;
    FSimpleDelegate OnFocusFooter;
    FPWWidgetDelegate OnReveal;
    /** Another school is described: its description starts at its beginning. */
    bool bReveal = false;
    FName LookingAt;
    EPWSchoolFilter Filter = EPWSchoolFilter::All;
    ELayout Layout = ELayout::Wide;
    int32 SeenRevision = -1;
    int32 LastFocused = INDEX_NONE;
    int32 Region = 1;
    float ViewHeight = 600.0f;
};
