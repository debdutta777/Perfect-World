#include "PerfectWorldCharacterCreatorSubsystem.h"

#include "CampusPlan.h"
#include "Engine/GameInstance.h"
#include "PerfectWorldCharacterCreatorFlow.h"
#include "PerfectWorldContentSubsystem.h"
#include "SchoolAdmissions.h"
#include "UI/PWSchoolWords.h"

// The school side of creation: reads the portable directory once, asks the admission rule and hands the page plain views.
// No sum, threshold or price is worked out here.

/** The school list and the plans drawn so far, kept for as long as the content they came from. */
struct FPWSchoolBook
{
    const PerfectWorld::ContentDb* Source = nullptr;
    PerfectWorld::SchoolCatalogue Catalogue;
    TMap<FName, FText> TypeNames;
    TMap<FName, TSharedPtr<const PerfectWorld::CampusPlan>> Plans;
};

static_assert(static_cast<int>(EPWSchoolState::Scholarship) == static_cast<int>(PerfectWorld::SchoolDecision::AdmittedWithScholarship));
static_assert(static_cast<int>(EPWSchoolMeasure::HouseholdLimit) == static_cast<int>(PerfectWorld::SchoolMeasure::HouseholdLimit));
static_assert(static_cast<int>(EPWCreationError::SchoolNotAdmitted) == static_cast<int>(PerfectWorld::CreationError::SchoolNotAdmitted));
static_assert(static_cast<int>(EPWResumePoint::School) == static_cast<int>(PerfectWorld::ResumePoint::School));

namespace
{
FString CsText(const std::string_view Value) { return PWCreatorFlow::FromUtf8(Value); }
FText CsWords(const std::string_view Value) { return FText::FromString(CsText(Value)); }
FName CsName(const std::string_view Value) { return FName(CsText(Value)); }

TArray<FText> CsList(const std::vector<std::string>& Lines)
{
    TArray<FText> Result;
    for (const std::string& Line : Lines) Result.Add(CsWords(Line));
    return Result;
}

FPWSchoolFigureView CsFigure(const PerfectWorld::SchoolFigure& Figure)
{
    FPWSchoolFigureView View;
    View.Value = Figure.Value;
    for (const PerfectWorld::SchoolFigurePart& Part : Figure.Parts)
    {
        FPWSchoolFigurePart& Row = View.Parts.AddDefaulted_GetRef();
        Row.TraitId = Part.TraitId.empty() ? FName(NAME_None) : CsName(Part.TraitId);
        for (const PerfectWorld::TraitDefinition& Trait : PerfectWorld::CharacterCreator::TraitDefinitions())
            if (Trait.Id == Part.TraitId) Row.TraitName = CsWords(Trait.DisplayName);
        Row.Rank = Part.Rank;
        Row.Points = Part.Points;
    }
    return View;
}

FPWSchoolNeedView CsShortfall(const PerfectWorld::SchoolShortfall& Gap)
{
    return {static_cast<EPWSchoolMeasure>(Gap.Measure), Gap.Have, Gap.Need, false};
}

FPWSchoolRouteView CsRoute(const PerfectWorld::SchoolEntryRoute& Route, const PerfectWorld::SchoolRouteAnswer& Answer,
                           const PerfectWorld::SchoolApplicant& Who)
{
    using PerfectWorld::SchoolMeasure;
    FPWSchoolRouteView View;
    View.Id = CsName(Route.Id);
    View.Name = CsWords(Route.Name);
    View.Places = CsWords(Route.Places);
    View.bAward = Route.Award;
    View.bOpen = Answer.Missing.empty();
    View.MonthlyRupees = Route.MonthlyRupees;
    View.MaxHouseholdRank = Route.MaxHouseholdRank;
    const auto Lacks = [&Answer](const SchoolMeasure Measure)
    {
        for (const PerfectWorld::SchoolShortfall& Gap : Answer.Missing) if (Gap.Measure == Measure) return true;
        return false;
    };
    View.bCostTooHigh = Lacks(SchoolMeasure::MonthlyCost);
    View.bHouseholdTooRich = Lacks(SchoolMeasure::HouseholdLimit);
    const auto Bar = [&View, &Lacks](const SchoolMeasure Measure, const int32 Have, const int32 Need)
    {
        if (Need > 0) View.Needs.Add({static_cast<EPWSchoolMeasure>(Measure), Have, Need, !Lacks(Measure)});
    };
    Bar(SchoolMeasure::Marks, Who.Marks, Route.Bars.Marks);
    Bar(SchoolMeasure::Physical, Who.Physical, Route.Bars.Physical);
    Bar(SchoolMeasure::Technical, Who.Technical, Route.Bars.Technical);
    Bar(SchoolMeasure::Creative, Who.Creative, Route.Bars.Creative);
    return View;
}

FPWSchoolView CsSchool(const FPWSchoolBook& Book, const PerfectWorld::SchoolProfile& Profile, const PerfectWorld::SchoolAdmission& Answer,
                       const PerfectWorld::SchoolApplicant& Who)
{
    FPWSchoolView View;
    View.Id = CsName(Profile.InstitutionId);
    FString Last = CsText(Profile.InstitutionId);
    Last.Split(TEXT("."), nullptr, &Last, ESearchCase::CaseSensitive, ESearchDir::FromEnd);
    View.CrestPicture = FName(*(TEXT("Look/crest_") + Last));
    View.Name = CsWords(Profile.Name);
    View.TypeName = Book.TypeNames.FindRef(CsName(Profile.SchoolTypeId));
    View.bGovernment = CsText(Profile.SchoolTypeId).Contains(TEXT("government"));
    View.Area = CsWords(Profile.Area);
    View.Character = CsWords(Profile.Character);
    View.Strengths = CsList(Profile.Strengths);
    View.Drawbacks = CsList(Profile.Drawbacks);

    View.State = static_cast<EPWSchoolState>(Answer.Decision);
    View.OrdinaryFeeRupees = Profile.MonthlyFeeRupees;
    View.MonthlyRupees = Answer.IsAdmitted() ? Answer.MonthlyRupees : Profile.MonthlyFeeRupees;
    View.LeftEachMonthRupees = Answer.LeftEachMonthRupees;
    View.bTight = Answer.IsTight;
    for (std::size_t Index = 0; Index < Profile.Routes.size() && Index < Answer.Routes.size(); ++Index)
    {
        FPWSchoolRouteView& Route = View.Routes.Add_GetRef(CsRoute(Profile.Routes[Index], Answer.Routes[Index], Who));
        Route.bOffered = Profile.Routes[Index].Id == Answer.RouteId;
    }
    for (const PerfectWorld::SchoolShortfall& Gap : Answer.Missing) View.Missing.Add(CsShortfall(Gap));

    View.Pupils = Profile.Pupils;
    View.ClassSize = Profile.ClassSize;
    View.TravelMinutes = Profile.Daily.TravelMinutes;
    View.TravelBy = CsWords(Profile.Daily.TravelBy);
    View.LaboratoryWaitMinutes = Profile.Daily.LaboratoryWaitMinutes;
    View.LibraryWaitMinutes = Profile.Daily.LibraryWaitMinutes;
    View.SportsWaitMinutes = Profile.Daily.SportsWaitMinutes;
    View.HomeworkMinutes = Profile.Daily.HomeworkMinutes;
    View.OutsideClassMinutes = PerfectWorld::SchoolDailyMinutesOutsideClass(Profile);
    View.Pressure = CsName(Profile.Daily.Pressure);
    View.UniformText = CsWords(Profile.Uniform.Description);
    View.UniformMain = FLinearColor::FromSRGBColor(FColor::FromHex(CsText(Profile.Uniform.MainColour)));
    View.UniformSecond = FLinearColor::FromSRGBColor(FColor::FromHex(CsText(Profile.Uniform.SecondColour)));
    const PerfectWorld::SchoolSite Site = PerfectWorld::ResolveSchoolSite(Profile.InstitutionId);
    View.bOwnCampus = Site.IsOwnCampus;
    View.bCanVisit = Site.CanVisit;
    return View;
}
} // namespace

const FPWSchoolBook* UPerfectWorldCharacterCreatorSubsystem::ReadSchoolBook() const
{
    const UGameInstance* Instance = GetGameInstance();
    const UPWContentSubsystem* Content = Instance != nullptr ? Instance->GetSubsystem<UPWContentSubsystem>() : nullptr;
    const PerfectWorld::ContentDb* Db = Content != nullptr ? Content->GetDb() : nullptr;
    if (Db == nullptr) return nullptr;
    if (!SchoolBook.IsValid() || SchoolBook->Source != Db)
    {
        PerfectWorld::SchoolCatalogueResult Loaded = PerfectWorld::LoadSchoolCatalogue(*Db);
        SchoolBook = MakeShared<FPWSchoolBook>();
        SchoolBook->Source = Db;
        if (Loaded.Ok()) SchoolBook->Catalogue = MoveTemp(Loaded.Catalogue);
        else UE_LOG(LogTemp, Error, TEXT("The school list cannot be read: %s"), *CsText(Loaded.Error));
        for (const PerfectWorld::ContentRecord* Record : Db->OfType("school_type"))
            if (const PerfectWorld::JsonValue* Name = Record->Data.Find("name")) SchoolBook->TypeNames.Add(CsName(Record->Id), CsWords(Name->String));
    }
    return SchoolBook->Catalogue.Schools.empty() ? nullptr : SchoolBook.Get();
}

const PerfectWorld::SchoolCatalogue* UPerfectWorldCharacterCreatorSubsystem::GetSchoolCatalogue() const
{
    const FPWSchoolBook* Book = ReadSchoolBook();
    return Book != nullptr ? &Book->Catalogue : nullptr;
}

PerfectWorld::OperationResult UPerfectWorldCharacterCreatorSubsystem::BeginLifeOf(PerfectWorld::CharacterCreator& Who) const
{
    // Without the list the core accepts Nabapara Vidyalaya only, which every character may attend.
    const PerfectWorld::SchoolCatalogue* Schools = GetSchoolCatalogue();
    return Schools != nullptr ? Who.StartLife(*Schools) : Who.StartLife();
}

FPWSchoolChoiceView UPerfectWorldCharacterCreatorSubsystem::GetSchoolChoice() const
{
    FPWSchoolChoiceView View;
    const FPWSchoolBook* Book = ReadSchoolBook();
    if (Book == nullptr)
    {
        View.Problem = PWSchoolWords::ListMissing();
        return View;
    }
    const PerfectWorld::SchoolApplicant Who = PerfectWorld::MakeSchoolApplicant(Creator);
    const PerfectWorld::SchoolFigures Figures = PerfectWorld::DeriveSchoolFigures(Creator);
    View.HouseholdRank = Who.HouseholdRank;
    View.Marks = CsFigure(Figures.ClassXMarks);
    View.Physical = CsFigure(Figures.Physical);
    View.Technical = CsFigure(Figures.Technical);
    View.Creative = CsFigure(Figures.Creative);
    const std::vector<PerfectWorld::SchoolAdmission> Answers = PerfectWorld::AssessAllSchools(Book->Catalogue, Who);
    for (std::size_t Index = 0; Index < Answers.size(); ++Index)
    {
        const PerfectWorld::SchoolProfile& Profile = Book->Catalogue.Schools[Index];
        View.MonthlyBudgetRupees = Answers[Index].MonthlyBudgetRupees;
        FPWSchoolView& School = View.Schools.Add_GetRef(CsSchool(*Book, Profile, Answers[Index], Who));
        School.bSelected = Profile.InstitutionId == Creator.School().InstitutionId;
    }
    return View;
}

bool UPerfectWorldCharacterCreatorSubsystem::GetChosenSchool(FPWSchoolView& Out) const
{
    const FPWSchoolBook* Book = ReadSchoolBook();
    const PerfectWorld::SchoolProfile* Profile = Book != nullptr ? Book->Catalogue.Find(Creator.School().InstitutionId) : nullptr;
    if (Profile == nullptr) return false;
    const PerfectWorld::SchoolApplicant Who = PerfectWorld::MakeSchoolApplicant(Creator);
    Out = CsSchool(*Book, *Profile, PerfectWorld::AssessSchoolAdmission(Book->Catalogue, *Profile, Who), Who);
    Out.bSelected = true;
    return true;
}

FName UPerfectWorldCharacterCreatorSubsystem::GetChosenSchoolId() const { return CsName(Creator.School().InstitutionId); }

bool UPerfectWorldCharacterCreatorSubsystem::ChooseSchool(const FName InstitutionId)
{
    const PerfectWorld::SchoolCatalogue* Schools = GetSchoolCatalogue();
    if (Schools == nullptr) return RecordFileError(PWSchoolWords::ListMissing());
    return RecordResult(PerfectWorld::ChooseSchool(Creator, *Schools, PWCreatorFlow::ToUtf8(InstitutionId.ToString())));
}

TSharedPtr<const PerfectWorld::CampusPlan> UPerfectWorldCharacterCreatorSubsystem::GetSchoolCampus(const FName InstitutionId) const
{
    const FPWSchoolBook* Book = ReadSchoolBook();
    if (Book == nullptr) return nullptr;
    if (const TSharedPtr<const PerfectWorld::CampusPlan>* Known = Book->Plans.Find(InstitutionId)) return *Known;
    const PerfectWorld::SchoolProfile* Profile = Book->Catalogue.Find(PWCreatorFlow::ToUtf8(InstitutionId.ToString()));
    if (Profile == nullptr) return nullptr;
    PerfectWorld::CampusPlanResult Drawn = PerfectWorld::DraftSchoolCampus(*Book->Source, *Profile);
    TSharedPtr<const PerfectWorld::CampusPlan> Plan;
    if (Drawn.Ok()) Plan = MakeShared<const PerfectWorld::CampusPlan>(MoveTemp(Drawn.Plan));
    else UE_LOG(LogTemp, Error, TEXT("No campus plan for %s: %s"), *InstitutionId.ToString(), *CsText(Drawn.Problems.front()));
    SchoolBook->Plans.Add(InstitutionId, Plan);
    return Plan;
}
