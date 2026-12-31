#pragma once

#include "CoreMinimal.h"
#include "PerfectWorldCharacterCreatorSubsystem.h"

/** Four very different characters who each spend exactly 1,000 points, for the school page's tests and the ui_new_life walk. */
namespace PWSchoolSamples
{
struct FCharacter
{
    const TCHAR* Name;
    TArray<TPair<const TCHAR*, int32>> Ranks;
};

/** Grew up in care, with low marks and no talent trained yet. */
inline FCharacter CareHome()
{
    return {TEXT("care home, low marks"), {{TEXT("personal_presentation"), 4}, {TEXT("guardian_support"), 3}, {TEXT("housing_stability"), 3}, {TEXT("perception"), 3},
        {TEXT("empathy"), 3}, {TEXT("confidence"), 3}, {TEXT("community_connections"), 3}, {TEXT("academic_foundation"), 1}, {TEXT("practical_experience"), 1}, {TEXT("adversity_resilience"), 3}}};
}
/** The richest household, with low marks. */
inline FCharacter Wealthy()
{
    return {TEXT("rich, low marks"), {{TEXT("household_resources"), 4}, {TEXT("guardian_support"), 3}, {TEXT("housing_stability"), 3}, {TEXT("learning_discipline"), 1}, {TEXT("perception"), 3},
        {TEXT("creative_aptitude"), 1}, {TEXT("empathy"), 3}, {TEXT("confidence"), 3}, {TEXT("community_connections"), 3}, {TEXT("adversity_resilience"), 3}}};
}
/** Little money at home, excellent marks. */
inline FCharacter Scholar()
{
    return {TEXT("poor, excellent marks"), {{TEXT("physical_presence"), 1}, {TEXT("personal_presentation"), 1}, {TEXT("household_resources"), 1}, {TEXT("guardian_support"), 3}, {TEXT("housing_stability"), 3},
        {TEXT("analytical_reasoning"), 3}, {TEXT("learning_discipline"), 4}, {TEXT("perception"), 1}, {TEXT("empathy"), 3}, {TEXT("confidence"), 1}, {TEXT("community_connections"), 1},
        {TEXT("academic_foundation"), 4}, {TEXT("practical_experience"), 1}, {TEXT("adversity_resilience"), 1}}};
}
/** Little money at home, a born athlete. */
inline FCharacter Athlete()
{
    return {TEXT("athlete"), {{TEXT("personal_presentation"), 1}, {TEXT("household_resources"), 1}, {TEXT("guardian_support"), 3}, {TEXT("housing_stability"), 1}, {TEXT("vitality"), 4}, {TEXT("strength"), 3},
        {TEXT("agility"), 3}, {TEXT("perception"), 1}, {TEXT("athletic_aptitude"), 4}, {TEXT("empathy"), 3}, {TEXT("confidence"), 1}, {TEXT("community_connections"), 1},
        {TEXT("academic_foundation"), 1}, {TEXT("adversity_resilience"), 1}}};
}

/** Gives the unfinished character these ranks through the core. False when the core refuses or points are left. */
inline bool Become(UPerfectWorldCharacterCreatorSubsystem& Creator, const FCharacter& Who)
{
    if (!Creator.ClearAllocation()) return false;
    for (const TPair<const TCHAR*, int32>& Rank : Who.Ranks) if (!Creator.SetTraitRank(FName(Rank.Key), Rank.Value)) return false;
    return Creator.GetCreationSummary().Remaining == 0;
}
} // namespace PWSchoolSamples
