#include "UI/PWCreationModel.h"

FPWCreationModel::FPWCreationModel(UPerfectWorldCharacterCreatorSubsystem* InSubsystem)
    : Subsystem(InSubsystem)
{
    Refresh();
}

void FPWCreationModel::Refresh()
{
    const UPerfectWorldCharacterCreatorSubsystem* Creator = Subsystem.Get();
    if (Creator == nullptr)
    {
        return;
    }
    Households = Creator->GetHouseholds();
    Traits = Creator->GetTraits();
    TraitGroups = Creator->GetTraitGroups();
    Presets = Creator->GetPresets();
    Streams = Creator->GetSchoolStreams();
    Identity = Creator->GetIdentity();
    SchoolReason = Creator->GetSchoolReason();
    OpeningHome = Creator->GetOpeningHome();
    Summary = Creator->GetCreationSummary();
    SchoolChoice = Creator->GetSchoolChoice();
    ++Revision;
}

bool FPWCreationModel::Commit(bool bSucceeded)
{
    bMessageIsGood = false;
    if (bSucceeded)
    {
        Message = FText::GetEmpty();
    }
    else
    {
        NoteRejection();
        if (const UPerfectWorldCharacterCreatorSubsystem* Creator = Subsystem.Get())
        {
            Message = Creator->GetLastErrorMessage();
        }
    }
    Refresh();
    return bSucceeded;
}

bool FPWCreationModel::Edit(TFunctionRef<bool(UPerfectWorldCharacterCreatorSubsystem&)> Change)
{
    UPerfectWorldCharacterCreatorSubsystem* Creator = Subsystem.Get();
    return Commit(Creator != nullptr && Change(*Creator));
}

void FPWCreationModel::ClearMessage()
{
    bMessageIsGood = false;
    Message = FText::GetEmpty();
}
