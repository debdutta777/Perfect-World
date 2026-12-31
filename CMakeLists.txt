cmake_minimum_required(VERSION 3.20)
project(PerfectWorldCore LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(PerfectWorldCore STATIC
    Source/PerfectWorldCore/Private/Appearance.cpp
    Source/PerfectWorldCore/Private/GameClock.cpp
    Source/PerfectWorldCore/Private/Condition.cpp
    Source/PerfectWorldCore/Private/CombatRules.cpp
    Source/PerfectWorldCore/Private/CombatDefs.cpp
    Source/PerfectWorldCore/Private/CombatMotion.cpp
    Source/PerfectWorldCore/Private/PracticeHall.cpp
    Source/PerfectWorldCore/Private/CharacterCreation.cpp
    Source/PerfectWorldCore/Private/CreationPresets.cpp
    Source/PerfectWorldCore/Private/CreationEdits.cpp
    Source/PerfectWorldCore/Private/WeekCompressionPlan.cpp
    Source/PerfectWorldCore/Private/WeekCompressionRun.cpp
    Source/PerfectWorldCore/Private/WeekCompressionCompare.cpp
    Source/PerfectWorldCore/Private/CountdownContent.cpp
    Source/PerfectWorldCore/Private/CountdownRules.cpp
    Source/PerfectWorldCore/Private/CountdownProfile.cpp
    Source/PerfectWorldCore/Private/CountdownOffers.cpp
    Source/PerfectWorldCore/Private/CountdownRun.cpp
    Source/PerfectWorldCore/Private/CountdownText.cpp
    Source/PerfectWorldCore/Private/StateDiff.cpp
    Source/PerfectWorldCore/Private/StateDiffLines.cpp
    Source/PerfectWorldCore/Private/CreationPresentation.cpp
    Source/PerfectWorldCore/Private/StreamPresentation.cpp
    Source/PerfectWorldCore/Private/CreationSaveSerialization.cpp
    Source/PerfectWorldCore/Private/CreationIdentity.cpp
    Source/PerfectWorldCore/Private/CreationIdentityText.cpp
    Source/PerfectWorldCore/Private/RealmCoordinate.cpp
    Source/PerfectWorldCore/Private/AwakenedProgression.cpp
    Source/PerfectWorldCore/Private/Json.cpp
    Source/PerfectWorldCore/Private/ContentRegistry.cpp
    Source/PerfectWorldCore/Private/ContentSchemas.cpp
    Source/PerfectWorldCore/Private/RealmGenerator.cpp
    Source/PerfectWorldCore/Private/WorldReducer.cpp
    Source/PerfectWorldCore/Private/WorldHash.cpp
    Source/PerfectWorldCore/Private/SaveStore.cpp
    Source/PerfectWorldCore/Private/GateSites.cpp
    Source/PerfectWorldCore/Private/RandomStreams.cpp
    Source/PerfectWorldCore/Private/ChunkDeltaStore.cpp
    Source/PerfectWorldCore/Private/DistrictGenerator.cpp
    Source/PerfectWorldCore/Private/DistrictLayouts.cpp
    Source/PerfectWorldCore/Private/DistrictLayoutsLand.cpp
    Source/PerfectWorldCore/Private/CityData.cpp
    Source/PerfectWorldCore/Private/WorldSave.cpp
    Source/PerfectWorldCore/Private/WorldSaveReader.cpp
    Source/PerfectWorldCore/Private/WorldDay.cpp
    Source/PerfectWorldCore/Private/AssetRegistry.cpp
    Source/PerfectWorldCore/Private/AssetReader.cpp
    Source/PerfectWorldCore/Private/AssetContractReader.cpp
    Source/PerfectWorldCore/Private/AssetGeometry.cpp
    Source/PerfectWorldCore/Private/AssetGameplay.cpp
    Source/PerfectWorldCore/Private/IdentityRegistry.cpp
    Source/PerfectWorldCore/Private/EventLog.cpp
    Source/PerfectWorldCore/Private/ContentFairness.cpp
    Source/PerfectWorldCore/Private/LatentStats.cpp
    Source/PerfectWorldCore/Private/ContentActivitySchemas.cpp
    Source/PerfectWorldCore/Private/Activities.cpp
    Source/PerfectWorldCore/Private/ActivityRunnerText.cpp
    Source/PerfectWorldCore/Private/Schedules.cpp
    Source/PerfectWorldCore/Private/SchedulePlan.cpp
    Source/PerfectWorldCore/Private/ScheduleText.cpp
    Source/PerfectWorldCore/Private/ContentProblemSchemas.cpp
    Source/PerfectWorldCore/Private/StructureModel.cpp
    Source/PerfectWorldCore/Private/StructureModelRun.cpp
    Source/PerfectWorldCore/Private/StructureModelText.cpp
    Source/PerfectWorldCore/Private/StructureCommon.cpp
    Source/PerfectWorldCore/Private/StructureExplain.cpp
    Source/PerfectWorldCore/Private/StructureExplainRun.cpp
    Source/PerfectWorldCore/Private/StructureExplainText.cpp
    Source/PerfectWorldCore/Private/StructureInvestigate.cpp
    Source/PerfectWorldCore/Private/StructureInvestigateRun.cpp
    Source/PerfectWorldCore/Private/StructureInvestigateText.cpp
    Source/PerfectWorldCore/Private/StructureCoordinate.cpp
    Source/PerfectWorldCore/Private/StructureCoordinateRun.cpp
    Source/PerfectWorldCore/Private/StructureCoordinateText.cpp
    Source/PerfectWorldCore/Private/ContentStructureSchemas.cpp
    Source/PerfectWorldCore/Private/ContentStructureCases.cpp
    Source/PerfectWorldCore/Private/ContentScheduleSchemas.cpp
    Source/PerfectWorldCore/Private/AttendanceBell.cpp
    Source/PerfectWorldCore/Private/Attendance.cpp
    Source/PerfectWorldCore/Private/AttendanceText.cpp
    Source/PerfectWorldCore/Private/PracticeWindow.cpp
    Source/PerfectWorldCore/Private/Relationships.cpp
    Source/PerfectWorldCore/Private/RelationshipsText.cpp
    Source/PerfectWorldCore/Private/ConductLedger.cpp
    Source/PerfectWorldCore/Private/ConductLedgerText.cpp
    Source/PerfectWorldCore/Private/OpportunityReceipts.cpp
    Source/PerfectWorldCore/Private/OpportunityReceiptsState.cpp
    Source/PerfectWorldCore/Private/OpportunityReceiptsText.cpp
    Source/PerfectWorldCore/Private/DayLoop.cpp
    Source/PerfectWorldCore/Private/DayLoopApply.cpp
    Source/PerfectWorldCore/Private/DayLoopText.cpp
    Source/PerfectWorldCore/Private/Checkpoints.cpp
    Source/PerfectWorldCore/Private/AptitudeProjection.cpp
    Source/PerfectWorldCore/Private/AptitudeProjectionProject.cpp
    Source/PerfectWorldCore/Private/AptitudeProjectionText.cpp
    Source/PerfectWorldCore/Private/ContentCalendarSchemas.cpp
    Source/PerfectWorldCore/Private/SchoolDirectory.cpp
    Source/PerfectWorldCore/Private/SchoolAdmissions.cpp
    Source/PerfectWorldCore/Private/CampusGrid.cpp
    Source/PerfectWorldCore/Private/CampusPlan.cpp
    Source/PerfectWorldCore/Private/CampusPlanRules.cpp
    Source/PerfectWorldCore/Private/SchoolCalendar.cpp
    Source/PerfectWorldCore/Private/SchoolCalendarRules.cpp
    Source/PerfectWorldCore/Private/ContentAssessmentSchemas.cpp
    Source/PerfectWorldCore/Private/Assessment.cpp
    Source/PerfectWorldCore/Private/AssessmentRun.cpp
    Source/PerfectWorldCore/Private/AssessmentText.cpp
    Source/PerfectWorldCore/Private/ContentAbilitySchemas.cpp
    Source/PerfectWorldCore/Private/AwakeningSignals.cpp
    Source/PerfectWorldCore/Private/AwakeningResolve.cpp
    Source/PerfectWorldCore/Private/AwakeningRecipes.cpp
    Source/PerfectWorldCore/Private/AwakeningProfile.cpp
    Source/PerfectWorldCore/Private/Tower.cpp
    Source/PerfectWorldCore/Private/ContentThreadSchemas.cpp
    Source/PerfectWorldCore/Private/ThreadTemplates.cpp
    Source/PerfectWorldCore/Private/ThreadTemplateRules.cpp
    Source/PerfectWorldCore/Private/Threads.cpp
    Source/PerfectWorldCore/Private/ThreadsRun.cpp
    Source/PerfectWorldCore/Private/ThreadsText.cpp
    Source/PerfectWorldCore/Private/TimeContractRules.cpp
    Source/PerfectWorldCore/Private/TimeContractResolve.cpp
    Source/PerfectWorldCore/Private/TimeContractText.cpp
    Source/PerfectWorldCore/Private/TimeContractContent.cpp
    Source/PerfectWorldCore/Private/TimeContractEquivalence.cpp
    Source/PerfectWorldCore/Private/Doors.cpp
    Source/PerfectWorldCore/Private/Conversation.cpp
    Source/PerfectWorldCore/Private/ConversationContent.cpp
    Source/PerfectWorldCore/Private/ConversationText.cpp
    Source/PerfectWorldCore/Private/NpcBehaviour.cpp
    Source/PerfectWorldCore/Private/LaneOrigin.cpp
    Source/PerfectWorldCore/Private/ConversationCareContent.cpp
    Source/PerfectWorldCore/Private/ConversationFarida.cpp
)
target_include_directories(PerfectWorldCore PUBLIC Source/PerfectWorldCore/Public)
target_compile_features(PerfectWorldCore PUBLIC cxx_std_20)

if(MSVC)
    target_compile_options(PerfectWorldCore PRIVATE /W4 /permissive-)
else()
    target_compile_options(PerfectWorldCore PRIVATE -Wall -Wextra -Wpedantic)
endif()

enable_testing()
add_executable(PerfectWorldCombatRulesTests Tests/CombatRulesTests.cpp)
target_link_libraries(PerfectWorldCombatRulesTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCombatRulesTests COMMAND PerfectWorldCombatRulesTests)
set_tests_properties(PerfectWorldCombatRulesTests PROPERTIES TIMEOUT 300)

add_executable(PerfectWorldPracticeHallTests Tests/PracticeHallTests.cpp)
target_link_libraries(PerfectWorldPracticeHallTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldPracticeHallTests COMMAND PerfectWorldPracticeHallTests)
set_tests_properties(PerfectWorldPracticeHallTests PROPERTIES TIMEOUT 300)

add_executable(PerfectWorldCoreTests Tests/CharacterCreationTests.cpp)
target_link_libraries(PerfectWorldCoreTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCoreTests COMMAND PerfectWorldCoreTests)

add_executable(PerfectWorldCreationPresetTests Tests/CreationPresetTests.cpp)
target_link_libraries(PerfectWorldCreationPresetTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCreationPresetTests COMMAND PerfectWorldCreationPresetTests)

add_executable(PerfectWorldCreationPresentationTests Tests/CreationPresentationTests.cpp)
target_link_libraries(PerfectWorldCreationPresentationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCreationPresentationTests COMMAND PerfectWorldCreationPresentationTests)

add_executable(PerfectWorldStreamPresentationTests Tests/StreamPresentationTests.cpp)
target_link_libraries(PerfectWorldStreamPresentationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldStreamPresentationTests COMMAND PerfectWorldStreamPresentationTests)

add_executable(PerfectWorldCreationIdentityTests Tests/CreationIdentityTests.cpp)
target_link_libraries(PerfectWorldCreationIdentityTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCreationIdentityTests COMMAND PerfectWorldCreationIdentityTests)

add_executable(PerfectWorldClockTests Tests/GameClockTests.cpp)
target_link_libraries(PerfectWorldClockTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldClockTests COMMAND PerfectWorldClockTests)

add_executable(PerfectWorldScheduleTests Tests/SchedulesTests.cpp Tests/SchedulesProgressTests.cpp)
target_link_libraries(PerfectWorldScheduleTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldScheduleTests COMMAND PerfectWorldScheduleTests)

add_executable(PerfectWorldConditionTests Tests/ConditionTests.cpp)
target_link_libraries(PerfectWorldConditionTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConditionTests COMMAND PerfectWorldConditionTests)

add_executable(PerfectWorldIdentityTests Tests/IdentityRegistryTests.cpp Tests/EventLogTests.cpp)
target_link_libraries(PerfectWorldIdentityTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldIdentityTests COMMAND PerfectWorldIdentityTests)

add_executable(PerfectWorldLatentStatsTests Tests/LatentStatsTests.cpp)
target_link_libraries(PerfectWorldLatentStatsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLatentStatsTests COMMAND PerfectWorldLatentStatsTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldActivitiesTests Tests/ActivitiesTests.cpp Tests/ActivitiesContentTests.cpp)
target_link_libraries(PerfectWorldActivitiesTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldActivitiesTests COMMAND PerfectWorldActivitiesTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldStructureModelTests Tests/StructureModelTests.cpp Tests/StructureModelFlowTests.cpp Tests/StructureModelContentTests.cpp)
target_link_libraries(PerfectWorldStructureModelTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldStructureModelTests COMMAND PerfectWorldStructureModelTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldStructureOthersTests Tests/StructureOthersTests.cpp Tests/StructureExplainTests.cpp Tests/StructureInvestigateTests.cpp
               Tests/StructureCoordinateTests.cpp Tests/StructureOthersContentTests.cpp Tests/StructureDistinctTests.cpp)
target_link_libraries(PerfectWorldStructureOthersTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldStructureOthersTests COMMAND PerfectWorldStructureOthersTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldAttendanceTests Tests/AttendanceTests.cpp Tests/AttendanceRoutineTests.cpp Tests/AttendanceRecordTests.cpp Tests/AttendanceTextTests.cpp Tests/AttendanceCalendarTests.cpp)
target_link_libraries(PerfectWorldAttendanceTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAttendanceTests COMMAND PerfectWorldAttendanceTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldPracticeTests Tests/PracticeWindowTests.cpp)
target_link_libraries(PerfectWorldPracticeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldPracticeTests COMMAND PerfectWorldPracticeTests)

add_executable(PerfectWorldRelationshipTests Tests/RelationshipsTests.cpp Tests/RelationshipsSaveTests.cpp)
target_link_libraries(PerfectWorldRelationshipTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRelationshipTests COMMAND PerfectWorldRelationshipTests)

add_executable(PerfectWorldConductTests Tests/ConductLedgerTests.cpp)
target_link_libraries(PerfectWorldConductTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConductTests COMMAND PerfectWorldConductTests)

add_executable(PerfectWorldReceiptTests Tests/OpportunityReceiptsTests.cpp Tests/OpportunityReceiptsTextTests.cpp)
target_link_libraries(PerfectWorldReceiptTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldReceiptTests COMMAND PerfectWorldReceiptTests)

add_executable(PerfectWorldDayLoopTests Tests/DayLoopTests.cpp Tests/DayLoopRefusalTests.cpp Tests/DayLoopSaveTests.cpp Tests/DayLoopRandomTests.cpp Tests/DayLoopCalendarTests.cpp Tests/DayLoopWorldTests.cpp)
target_link_libraries(PerfectWorldDayLoopTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDayLoopTests COMMAND PerfectWorldDayLoopTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldAptitudeTests Tests/AptitudeProjectionTests.cpp Tests/AptitudeProjectionTextTests.cpp)
target_link_libraries(PerfectWorldAptitudeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAptitudeTests COMMAND PerfectWorldAptitudeTests)

add_executable(PerfectWorldSchoolCalendarTests Tests/SchoolCalendarTests.cpp Tests/SchoolCalendarContentTests.cpp)
target_link_libraries(PerfectWorldSchoolCalendarTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolCalendarTests COMMAND PerfectWorldSchoolCalendarTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldAssessmentTests Tests/AssessmentTests.cpp Tests/AssessmentMarkingTests.cpp Tests/AssessmentSaveTests.cpp
               Tests/AssessmentContentTests.cpp)
target_link_libraries(PerfectWorldAssessmentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAssessmentTests COMMAND PerfectWorldAssessmentTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldAwakeningTests Tests/AwakeningTests.cpp Tests/AwakeningPersonaTests.cpp Tests/AwakeningProfileTests.cpp)
target_link_libraries(PerfectWorldAwakeningTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAwakeningTests COMMAND PerfectWorldAwakeningTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldTowerTests Tests/TowerTests.cpp)
target_link_libraries(PerfectWorldTowerTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTowerTests COMMAND PerfectWorldTowerTests)

add_executable(PerfectWorldThreadTests Tests/ThreadsTests.cpp Tests/ThreadsContentTests.cpp Tests/ThreadsRunTests.cpp
               Tests/ThreadsEquivalenceTests.cpp Tests/ThreadsSaveTests.cpp)
target_link_libraries(PerfectWorldThreadTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldThreadTests COMMAND PerfectWorldThreadTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldTimeContractTests Tests/TimeContractTests.cpp Tests/TimeContractResolveTests.cpp
               Tests/TimeContractContentTests.cpp Tests/TimeContractEquivalenceTests.cpp)
target_link_libraries(PerfectWorldTimeContractTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTimeContractTests COMMAND PerfectWorldTimeContractTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldRealmTests Tests/RealmCoordinateTests.cpp)
target_link_libraries(PerfectWorldRealmTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRealmTests COMMAND PerfectWorldRealmTests)

add_executable(PerfectWorldRealmGeneratorTests Tests/RealmGeneratorTests.cpp)
target_link_libraries(PerfectWorldRealmGeneratorTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRealmGeneratorTests COMMAND PerfectWorldRealmGeneratorTests)

add_executable(PerfectWorldReducerTests Tests/WorldReducerTests.cpp)
target_link_libraries(PerfectWorldReducerTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldReducerTests COMMAND PerfectWorldReducerTests)

add_executable(PerfectWorldWorldHashTests Tests/WorldHashTests.cpp)
target_link_libraries(PerfectWorldWorldHashTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldHashTests COMMAND PerfectWorldWorldHashTests)

add_executable(PerfectWorldWorldSaveTests Tests/WorldSaveTests.cpp Tests/WorldSaveDayTests.cpp)
target_link_libraries(PerfectWorldWorldSaveTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldSaveTests COMMAND PerfectWorldWorldSaveTests)

add_executable(PerfectWorldSaveStoreTests Tests/SaveStoreTests.cpp)
target_link_libraries(PerfectWorldSaveStoreTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSaveStoreTests COMMAND PerfectWorldSaveStoreTests)

add_executable(PerfectWorldGateTests Tests/GateSitesTests.cpp)
target_link_libraries(PerfectWorldGateTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldGateTests COMMAND PerfectWorldGateTests)

add_executable(PerfectWorldRandomTests Tests/RandomStreamsTests.cpp)
target_link_libraries(PerfectWorldRandomTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRandomTests COMMAND PerfectWorldRandomTests)

add_executable(PerfectWorldChunkDeltaTests Tests/ChunkDeltaStoreTests.cpp)
target_link_libraries(PerfectWorldChunkDeltaTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldChunkDeltaTests COMMAND PerfectWorldChunkDeltaTests)

add_executable(PerfectWorldDistrictTests Tests/DistrictGeneratorTests.cpp)
target_link_libraries(PerfectWorldDistrictTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDistrictTests COMMAND PerfectWorldDistrictTests ${CMAKE_SOURCE_DIR}/Data/Content)

add_executable(PerfectWorldAwakenedTests Tests/AwakenedProgressionTests.cpp)
target_link_libraries(PerfectWorldAwakenedTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAwakenedTests COMMAND PerfectWorldAwakenedTests)

add_executable(PerfectWorldContentTests Tests/ContentRegistryTests.cpp)
target_link_libraries(PerfectWorldContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldContentTests COMMAND PerfectWorldContentTests)

add_executable(PerfectWorldAssetTests Tests/AssetRegistryTests.cpp)
target_link_libraries(PerfectWorldAssetTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAssetTests COMMAND PerfectWorldAssetTests)

# The content validator tool (ROADMAP M1-06): the real data must pass, and each
# bad fixture must fail for the reason it was written to demonstrate.
add_executable(pwcontent Tools/ContentCheck/main.cpp)
target_link_libraries(pwcontent PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldContentData COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Data/Content)
foreach(fixture_and_issue
        "bad_duplicate_id|duplicate ID"
        "bad_dangling_ref|which does not exist"
        "bad_unknown_field|unknown field"
        "bad_unit|must be a whole number"
        "bad_range|outside 0..4"
        "bad_semantic|share a householdResourcesRank"
        "bad_json|not valid JSON"
        "bad_prefix|must start with"
        "bad_fairness_religion|keys a modifier on religion"
        "bad_fairness_language|keys a modifier on language"
        "bad_fairness_stream|keys a modifier on stream"
        "bad_fairness_family|keys a modifier on family"
        "bad_skill_seed|which is not a creation trait"
        "bad_attribute_set|the attribute set is missing"
        "bad_activity_split|sums to 900 parts per thousand, not exactly 1000"
        "bad_activity_skill|which does not exist"
        "bad_activity_duration|outside 1..1440"
        "bad_problem_few_cases|needs at least 8 cases, found 2"
        "bad_problem_duplicate_variation|repeats the unknown, role and scarce resource of problem_case.fixture_a"
        "bad_problem_template|wants exactly 1 stock quantity, found 2"
        "bad_problem_unknown_kind|the unknown quantity is a inflow, but the case says its unknown is a stock"
        "bad_problem_method|is not one of the family's methods"
        "bad_problem_role|its role presenter is not a role the family allows"
        "bad_problem_link|sound link l_flow_adds must join an inflow (adds)")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# The asset registry (ROADMAP M1-07): the real contracts and assets must pass,
# and each bad fixture must fail for the reason it was written to demonstrate.
add_test(NAME PerfectWorldAssetData COMMAND pwcontent assets ${CMAKE_SOURCE_DIR}/Data)
foreach(fixture_and_issue
        "bad_anchor_outside|lies outside the outer envelope"
        "bad_missing_clearance|missing required field"
        "bad_door_height|must be exactly 2100 mm"
        "bad_unknown_family|unknown family"
        "bad_duplicate_id|duplicate ID"
        "bad_unknown_field|unknown field")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 issue)
    add_test(NAME PerfectWorldAssetFixture_${fixture}
             COMMAND pwcontent assets ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Assets/${fixture} --expect-issue "${issue}")
endforeach()

# Bell schedules (ROADMAP M2-07): each fixture directory carries several bad schedules, one per rule,
# so an entry is "directory|test name|issue text" and every issue text is unique to its rule.
foreach(fixture_and_issue
        "bad_bell_schedule|overlap|overlaps block 2"
        "bad_bell_schedule|bell_order|the bells are not in ascending order"
        "bad_bell_schedule|subject|which is not taught in the humanities stream"
        "bad_bell_schedule|hours|after the school hours end"
        "bad_bell_streams|shared_bells|one school rings one set of bells"
        "bad_bell_streams|duplicate_stream|a second science schedule"
        "bad_bell_streams|missing_stream|has no schedule for the commerce stream")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 rule)
    list(GET parts 2 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}_${rule}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# The other three structures (ROADMAP M2-09): each fixture directory carries several bad records, one per rule,
# so an entry is "directory|test name|issue text" and every issue text is unique to its rule.
foreach(fixture_and_issue
        "bad_explain_cases|unsupported|the defensible claim c_a needs at least 2 supporting evidence items, found 1"
        "bad_explain_cases|unbounded|the defensible claim c_a has no limitation that bounds it"
        "bad_explain_cases|no_indefensible|needs at least one indefensible claim"
        "bad_explain_cases|dangling|evidence e_a1 names the claim c_nope, which the case does not have"
        "bad_explain_cases|duplicate_role|the family's roles names author twice"
        "bad_investigate_cases|two_faults|exactly one cause must be the fault, found 2"
        "bad_investigate_cases|all_causes|test t_3 must implicate some, but not all, of the causes"
        "bad_investigate_cases|same_cost|the tests all cost the same"
        "bad_investigate_cases|unseparable|no test tells the cause c_a from c_b"
        "bad_coordinate_cases|no_self|exactly one member must be the player's own (self), found 0"
        "bad_coordinate_cases|player_fact|the critical fact f_1 is held by the player"
        "bad_coordinate_cases|no_critical|needs at least one critical fact"
        "bad_coordinate_cases|no_assignment|no assignment keeps every member within capacity"
        "bad_coordinate_cases|many_holders|members holding a critical fact, found 2"
        "bad_structure_records|explain_beats|the explain structure's beats must be claim, evidence, limitation, in that order"
        "bad_structure_records|investigate_decisions|the investigate structure's decisions must be run_test, diagnose, report_inconclusive"
        "bad_structure_records|coordinate_period|the coordinate structure's period is 9 units of 5 minutes"
        "bad_structure_links|explain_engine|needs a structure whose engine is explain, but its structure's engine is coordinate"
        "bad_structure_links|investigate_engine|needs a structure whose engine is investigate, but its structure's engine is explain"
        "bad_structure_links|coordinate_engine|needs a structure whose engine is coordinate, but its structure's engine is investigate"
        "bad_structure_links|small_classroom_family|a classroom explain family declares at least 3 cases"
        "bad_structure_links|few_cases|needs at least 4 cases, found 0")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 rule)
    list(GET parts 2 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}_${rule}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# The 2042-43 school calendar (ROADMAP M3-09): one fixture directory carries a calendar per rule, so an entry is
# "directory|test name|issue text" and every issue text is unique to its rule.
foreach(fixture_and_issue
        "bad_calendar|date_missing|is not a date that exists"
        "bad_calendar|date_format|is not written YYYY-MM-DD"
        "bad_calendar|term_overlap|term term_2 overlaps term term_1"
        "bad_calendar|range_order|holiday durga_puja ends before it starts"
        "bad_calendar|outside_window|lies outside the calendar's window"
        "bad_calendar|gap|2042-11-03 is in neither a term nor a break"
        "bad_calendar|holiday_unexplained|holiday durga_puja (2042-10-20 to 2042-11-04) is not wholly inside a term or a break"
        "bad_calendar|break_straddle|break puja_vacation straddles the edge of term term_1"
        "bad_calendar|assessment_term|assessment unit_test_1 (2042-07-28 to 2042-08-01) is not inside its term term_2"
        "bad_calendar|sports_weekend|event sports_day on 2042-12-06 is not on a school day"
        "bad_calendar|missing_independence|the calendar must declare the holiday independence_day on 2042-08-15"
        "bad_calendar|ten_days_school|the ten days after the Awakening have no school, but 2043-02-02 is a school day"
        "bad_calendar|approximate_note|festival durga_puja has an approximate date"
        "bad_calendar|exam_gap|the examination must be exactly 10 days after the Awakening"
        "bad_calendar|not_a_school|the institution institution.nga is not a school"
        # Assessment papers (ROADMAP M3-07): one paper per rule.
        "bad_assessment_paper|units|a paper is 90 minutes: 18 units of 5 minutes"
        "bad_assessment_paper|groups|a paper has 5 question groups, found 4"
        "bad_assessment_paper|marks|group g1 is worth 10 marks, not 20"
        "bad_assessment_paper|duplicate_group|the group id g1 is used twice"
        "bad_assessment_paper|missing_case|group g1 names the case problem_case.xi_no_such, which does not exist"
        "bad_assessment_paper|case_type|a calendar, but its structure model needs a problem_case"
        "bad_assessment_paper|repeat_case|group g2 repeats the case problem_case.a"
        "bad_assessment_paper|window|has no assessment window quarterly")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 rule)
    list(GET parts 2 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}_${rule}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# Ability recipes (ROADMAP M4-02): one fixture directory carries a recipe per rule, so an entry is
# "directory|test name|issue text" and every issue text is unique to its rule.
foreach(fixture_and_issue
        "bad_ability_recipe|fallback_asks|a fallback recipe asks for no evidence"
        "bad_ability_recipe|none_asked|an evidence recipe needs 1 to 3 requirements, found 0"
        "bad_ability_recipe|four_asked|an evidence recipe needs 1 to 3 requirements, found 4"
        "bad_ability_recipe|twice|requires the signal bodywork twice"
        "bad_ability_shape|unknown_signal|has an unknown value"
        "bad_ability_shape|min_range|is 2000, outside 1..1000"
        "bad_ability_shape|unknown_field|in ability_recipe"
        "bad_ability_set|two_fallbacks|the tattva agni has 2 fallback recipes"
        "bad_ability_set|no_fallback|the tattva vayu has 0 fallback recipes"
        "bad_ability_set|conduct_only|the tattva jala has no evidence recipe a student who never entered the dungeon can earn"
        "bad_ability_set|no_evidence|the tattva akasha has no evidence recipe")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 rule)
    list(GET parts 2 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}_${rule}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# Thread templates (ROADMAP M3-06): one fixture directory carries a template per rule (and the calendar they name), so an
# entry is "directory|test name|issue text" and every issue text is unique to its rule.
foreach(fixture_and_issue
        "bad_thread|intensity|stage s2 intensity 400 does not rise above 600"
        "bad_thread|clock|the clock runs 300 days in total, over the limit of 200"
        "bad_thread|few_stages|needs 3 to 6 stages, found 2"
        "bad_thread|scene_first|the first stage must not be a scene: a thread begins quietly"
        "bad_thread|default_repaired|the default resolution mended is repaired: an untouched thread does not mend itself"
        "bad_thread|unreachable|resolution mended is never reached: no trigger resolves it and it is not the default"
        "bad_thread|no_agency|no event trigger eases or resolves the thread, so nothing the player does can change its course"
        "bad_thread|role_unused|role bystander is never used by an expression or a condition"
        "bad_thread|calendar_span|names the calendar span 'pongal', which calendar.nabapara_2042_43 does not have"
        "bad_thread|fair_role|role religion_peer is keyed on 'religion', which no thread may depend on"
        "bad_thread|fair_event|event type 'spoke_same_language' is keyed on 'language', which no thread may depend on"
        "bad_thread|unknown_stage|armedFrom 's7' is not a stage of the template"
        "bad_thread|trigger_role|names the role 'stranger', which is not a role of the template")
    string(REPLACE "|" ";" parts "${fixture_and_issue}")
    list(GET parts 0 fixture)
    list(GET parts 1 rule)
    list(GET parts 2 issue)
    add_test(NAME PerfectWorldContentFixture_${fixture}_${rule}
             COMMAND pwcontent validate ${CMAKE_SOURCE_DIR}/Tests/Fixtures/Content/${fixture} --expect-issue "${issue}")
endforeach()

# Week compression and the persistent-state diff (ROADMAP M3-02). The tool is built first and its path is
# the test's second argument, so the test can run the real command line.
add_executable(pwstatediff Tools/StateDiff/main.cpp)
target_link_libraries(pwstatediff PRIVATE PerfectWorldCore)
add_executable(PerfectWorldWeekTests Tests/WeekCompressionTests.cpp Tests/WeekCompressionRefusalTests.cpp
               Tests/WeekCompressionRulesTests.cpp Tests/WeekCompressionRandomTests.cpp Tests/StateDiffTests.cpp
               Tests/StateDiffMutationTests.cpp Tests/StateDiffSaveTests.cpp)
target_link_libraries(PerfectWorldWeekTests PRIVATE PerfectWorldCore)
add_dependencies(PerfectWorldWeekTests pwstatediff)
add_test(NAME PerfectWorldWeekTests COMMAND PerfectWorldWeekTests ${CMAKE_SOURCE_DIR}/Data/Content $<TARGET_FILE:pwstatediff>)

# Doors and conversation: the portable rules the first enterable home and the first talkable adult need
# (LANE_LIFE_IMPLEMENTATION stage 3 rows 3.1/3.3 and stage 5 rows 5.1/5.2, minimal slice).
add_executable(PerfectWorldDoorsTests Tests/DoorsTests.cpp)
target_link_libraries(PerfectWorldDoorsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorsTests COMMAND PerfectWorldDoorsTests)

add_executable(PerfectWorldConversationTests Tests/ConversationTests.cpp)
target_link_libraries(PerfectWorldConversationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationTests COMMAND PerfectWorldConversationTests)

add_executable(PerfectWorldNpcBehaviourTests Tests/NpcBehaviourTests.cpp)
target_link_libraries(PerfectWorldNpcBehaviourTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNpcBehaviourTests COMMAND PerfectWorldNpcBehaviourTests)
add_executable(PerfectWorldConversationHouseholdTests Tests/ConversationHouseholdTests.cpp)
target_link_libraries(PerfectWorldConversationHouseholdTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationHouseholdTests COMMAND PerfectWorldConversationHouseholdTests)

# The ten days (ROADMAP M4-03).
add_executable(PerfectWorldCountdownTests Tests/CountdownTests.cpp Tests/CountdownRulesTests.cpp Tests/CountdownObligationTests.cpp
               Tests/CountdownReloadTests.cpp Tests/CountdownStrategyTests.cpp)
target_link_libraries(PerfectWorldCountdownTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCountdownTests COMMAND PerfectWorldCountdownTests ${CMAKE_SOURCE_DIR}/Data/Content)

# Lane origin binding (order O); integrator may move the source into the core library list.
add_executable(PerfectWorldLaneOriginTests Tests/LaneOriginTests.cpp)
target_link_libraries(PerfectWorldLaneOriginTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneOriginTests COMMAND PerfectWorldLaneOriginTests)

# Care worker conversation catalogue (order CC).
add_executable(PerfectWorldConversationCareTests Tests/ConversationCareTests.cpp)
target_link_libraries(PerfectWorldConversationCareTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationCareTests COMMAND PerfectWorldConversationCareTests)
# Farida Qadri's conversation (order CF).
add_executable(PerfectWorldConversationFaridaTests Tests/ConversationFaridaTests.cpp)
target_link_libraries(PerfectWorldConversationFaridaTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationFaridaTests COMMAND PerfectWorldConversationFaridaTests)
# Order S: shared content-schema dispatch remains owned by CAT.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/FaridaSchedule.cpp
    Source/PerfectWorldCore/Private/ContentNpcScheduleSchemas.cpp)
add_executable(PerfectWorldFaridaScheduleTests Tests/FaridaScheduleTests.cpp)
target_include_directories(PerfectWorldFaridaScheduleTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldFaridaScheduleTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldFaridaScheduleTests COMMAND PerfectWorldFaridaScheduleTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.farida_qadri.json)

# World lane transactions (orders CK+TX): conversation and door commands in the reducer, due-now draining, atomic charging.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldConversation.cpp)
add_executable(PerfectWorldLaneTransactionsTests Tests/WorldLaneTransactionsTests.cpp)
target_link_libraries(PerfectWorldLaneTransactionsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneTransactionsTests COMMAND PerfectWorldLaneTransactionsTests)

# Generic NPC schedule loader and the care worker's duty schedule (order CT).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/NpcScheduleContent.cpp)
add_executable(PerfectWorldNpcScheduleContentTests Tests/NpcScheduleContentTests.cpp)
target_include_directories(PerfectWorldNpcScheduleContentTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldNpcScheduleContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNpcScheduleContentTests COMMAND PerfectWorldNpcScheduleContentTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.care_worker.json)

# Order SV/HS/ST: world save v8 lane authority.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldLaneSave.cpp)
target_sources(PerfectWorldWorldSaveTests PRIVATE Tests/WorldSaveLaneTests.cpp)

# Order AN: Anindita Sen (stationery proprietor): schedule, conversation, world save v8 round trip.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationAnindita.cpp)
add_executable(PerfectWorldAninditaScheduleTests Tests/AninditaScheduleTests.cpp)
target_include_directories(PerfectWorldAninditaScheduleTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldAninditaScheduleTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAninditaScheduleTests COMMAND PerfectWorldAninditaScheduleTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.anindita_sen.json)
add_executable(PerfectWorldConversationAninditaTests Tests/ConversationAninditaTests.cpp)
target_link_libraries(PerfectWorldConversationAninditaTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationAninditaTests COMMAND PerfectWorldConversationAninditaTests)
add_executable(PerfectWorldWorldSaveAninditaTests Tests/WorldSaveAninditaTests.cpp)
target_link_libraries(PerfectWorldWorldSaveAninditaTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldSaveAninditaTests COMMAND PerfectWorldWorldSaveAninditaTests)

# LL-03: parametric interior kit (portable layout: walls, rooms, anchors, clearances, lights, routes).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/LaneInteriorLayout.cpp
    Source/PerfectWorldCore/Private/LaneInteriorBuilder.cpp
    Source/PerfectWorldCore/Private/LaneInteriorFurnish.cpp
    Source/PerfectWorldCore/Private/LaneInteriorTwoRoom.cpp
    Source/PerfectWorldCore/Private/LaneInteriorShared.cpp)
add_executable(PerfectWorldLaneInteriorLayoutTests Tests/LaneInteriorLayoutTests.cpp)
target_link_libraries(PerfectWorldLaneInteriorLayoutTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneInteriorLayoutTests COMMAND PerfectWorldLaneInteriorLayoutTests)

# LL-02 submission 2a: built stationery door hours, egress and ten-door save migration.
add_executable(PerfectWorldStationeryDoorTests Tests/StationeryDoorTests.cpp)
target_link_libraries(PerfectWorldStationeryDoorTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldStationeryDoorTests COMMAND PerfectWorldStationeryDoorTests)

# LL-03 submission 2: catalogue of kit-built frontages (pinned footprints, ids, variants) proved against the lane generator.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LaneFrontageCatalogue.cpp)
add_executable(PerfectWorldLaneFrontageCatalogueTests Tests/LaneFrontageCatalogueTests.cpp)
target_link_libraries(PerfectWorldLaneFrontageCatalogueTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneFrontageCatalogueTests COMMAND PerfectWorldLaneFrontageCatalogueTests)

# Review step 4: Mira Sen (Commerce classmate, Anindita's daughter): schedule, conversation, world save v8 round trip.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationMira.cpp)
add_executable(PerfectWorldMiraScheduleTests Tests/MiraScheduleTests.cpp)
target_include_directories(PerfectWorldMiraScheduleTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldMiraScheduleTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldMiraScheduleTests COMMAND PerfectWorldMiraScheduleTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.mira_sen.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.anindita_sen.json)
add_executable(PerfectWorldConversationMiraTests Tests/ConversationMiraTests.cpp)
target_link_libraries(PerfectWorldConversationMiraTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldConversationMiraTests COMMAND PerfectWorldConversationMiraTests)
add_executable(PerfectWorldWorldSaveMiraTests Tests/WorldSaveMiraTests.cpp)
target_link_libraries(PerfectWorldWorldSaveMiraTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldSaveMiraTests COMMAND PerfectWorldWorldSaveMiraTests)

# NL-03: general-goods and workshop furniture sets for the two-room shop (portable core; tests live in LaneInteriorLayoutTests).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LaneInteriorShopFurniture.cpp)
add_executable(PerfectWorldLaneInteriorShopFurnitureTests Tests/LaneInteriorShopFurnitureTests.cpp)
target_link_libraries(PerfectWorldLaneInteriorShopFurnitureTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneInteriorShopFurnitureTests COMMAND PerfectWorldLaneInteriorShopFurnitureTests)

# NL-01: sixteen-door roster, visiting access and the frozen historical v8 door fixtures (10 and 11 doors).
target_compile_definitions(PerfectWorldWorldSaveTests PRIVATE PW_DOORS_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")

# UP-05: stair contract (flights, landings, slab openings, guards, headroom volumes) and its portable tests.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LaneStairLayout.cpp)
add_executable(PerfectWorldLaneStairLayoutTests Tests/LaneStairLayoutTests.cpp)
target_link_libraries(PerfectWorldLaneStairLayoutTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneStairLayoutTests COMMAND PerfectWorldLaneStairLayoutTests)

# UP-03a: Subrata Dey (lane caretaker): schedule test, then conversation and world save v8 round trip test.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationSubrata.cpp)
add_executable(PerfectWorldSubrataLifeTests Tests/SubrataLifeTests.cpp)
target_include_directories(PerfectWorldSubrataLifeTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldSubrataLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSubrataLifeTests COMMAND PerfectWorldSubrataLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.subrata_dey.json)
add_executable(PerfectWorldSubrataConversationTests Tests/SubrataConversationTests.cpp)
target_link_libraries(PerfectWorldSubrataConversationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSubrataConversationTests COMMAND PerfectWorldSubrataConversationTests)

# NR-02: Nirmal Bose, unit A life, conversation interruption and persisted memory/receipts.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationNirmal.cpp)
add_executable(PerfectWorldNirmalLifeTests Tests/NirmalLifeTests.cpp)
target_include_directories(PerfectWorldNirmalLifeTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldNirmalLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNirmalLifeTests COMMAND PerfectWorldNirmalLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.nirmal_bose.json)

# NR-01: Rupa Ghosh (tea row house resident): schedule and visiting-hours test, then conversation and world save v8 round trip test.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationRupa.cpp)
add_executable(PerfectWorldRupaLifeTests Tests/RupaLifeTests.cpp)
target_include_directories(PerfectWorldRupaLifeTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldRupaLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRupaLifeTests COMMAND PerfectWorldRupaLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.rupa_ghosh.json)
add_executable(PerfectWorldRupaConversationTests Tests/RupaConversationTests.cpp)
target_link_libraries(PerfectWorldRupaConversationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRupaConversationTests COMMAND PerfectWorldRupaConversationTests)

# NR-03: Sahana Mitra (tall-flats unit B resident): schedule, visiting hours, independence from unit A, conversation and world save round trip.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationSahana.cpp)
add_executable(PerfectWorldSahanaLifeTests Tests/SahanaLifeTests.cpp)
target_include_directories(PerfectWorldSahanaLifeTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldSahanaLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSahanaLifeTests COMMAND PerfectWorldSahanaLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.sahana_mitra.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.nirmal_bose.json)

# NR-06: the tall flats' first real stair and upper dwelling (portable layout and tests).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LaneTallFlatsLayout.cpp)
add_executable(PerfectWorldLaneTallFlatsLayoutTests Tests/LaneTallFlatsLayoutTests.cpp)
target_link_libraries(PerfectWorldLaneTallFlatsLayoutTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneTallFlatsLayoutTests COMMAND PerfectWorldLaneTallFlatsLayoutTests)

# Doors 20: NR-05's three frontage doors and NR-06's upper flat join the roster; pw.doors/2 sixteen-door saves migrate (frozen fixture world_v8_doors_16.json).
add_executable(PerfectWorldDoorsRoster20Tests Tests/DoorsRoster20Tests.cpp)
target_link_libraries(PerfectWorldDoorsRoster20Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorsRoster20Tests COMMAND PerfectWorldDoorsRoster20Tests)

# R4-01: three public browsing frontages and the explicit 20 -> 23 door-roster edition.
add_executable(PerfectWorldDoorsRoster23Tests Tests/DoorsRoster23Tests.cpp)
target_link_libraries(PerfectWorldDoorsRoster23Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorsRoster23Tests COMMAND PerfectWorldDoorsRoster23Tests)

# R4-03: talkable vendor/passers and shared authored ambient routes.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/LaneAmbient.cpp
    Source/PerfectWorldCore/Private/ConversationAmbient.cpp)
add_executable(PerfectWorldLaneAmbientTests Tests/LaneAmbientTests.cpp)
target_link_libraries(PerfectWorldLaneAmbientTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneAmbientTests COMMAND PerfectWorldLaneAmbientTests ${CMAKE_SOURCE_DIR}/Data/Content)

# R4-02: the two working proprietors (Debashis Pal, repair workshop; Mahua Saha, hardware store): schedules, conversations and world save.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationDebashis.cpp
                                        Source/PerfectWorldCore/Private/ConversationMahua.cpp)
add_executable(PerfectWorldProprietorLifeTests Tests/ProprietorLifeTests.cpp)
target_include_directories(PerfectWorldProprietorLifeTests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldProprietorLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldProprietorLifeTests COMMAND PerfectWorldProprietorLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.debashis_pal.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.mahua_saha.json)
add_executable(PerfectWorldProprietorConversationTests Tests/ProprietorConversationTests.cpp)
target_link_libraries(PerfectWorldProprietorConversationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldProprietorConversationTests COMMAND PerfectWorldProprietorConversationTests)

# R4-04: authoritative dated encounters and current-fact journal projection.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LaneJournal.cpp)
add_executable(PerfectWorldLaneJournalTests Tests/LaneJournalTests.cpp)
target_link_libraries(PerfectWorldLaneJournalTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldLaneJournalTests PRIVATE PW_JOURNAL_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldLaneJournalTests COMMAND PerfectWorldLaneJournalTests)

# R53: explicit 23 -> 26 roster migration and three more unstaffed frontages.
add_executable(PerfectWorldDoorsRoster26Tests Tests/DoorsRoster26Tests.cpp)
target_link_libraries(PerfectWorldDoorsRoster26Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorsRoster26Tests COMMAND PerfectWorldDoorsRoster26Tests)

# R5-01: old-house and upper-flat residents; shared registration snippets are in R5-01_notes.md.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationResidentsR5.cpp)
add_executable(PerfectWorldResidentsR5Tests Tests/ResidentsR5Tests.cpp)
target_include_directories(PerfectWorldResidentsR5Tests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldResidentsR5Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldResidentsR5Tests COMMAND PerfectWorldResidentsR5Tests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.prabir_chatterjee.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.ishita_banerjee.json)

# R5-04: opt-in, transient work/needs decisions; legacy behaviour regression for every authored person.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/NpcBehaviourWork.cpp)
add_executable(PerfectWorldNpcBehaviourWorkTests Tests/NpcBehaviourWorkTests.cpp)
target_link_libraries(PerfectWorldNpcBehaviourWorkTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNpcBehaviourWorkTests COMMAND PerfectWorldNpcBehaviourWorkTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.debashis_pal.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.mahua_saha.json)
add_executable(PerfectWorldNpcBehaviourRegressionTests Tests/NpcBehaviourRegressionTests.cpp)
target_link_libraries(PerfectWorldNpcBehaviourRegressionTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNpcBehaviourRegressionTests COMMAND PerfectWorldNpcBehaviourRegressionTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule)

# R71: deterministic authored neighbourhood overlay; no content registry, save or hash changes.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/NeighbourhoodPlan.cpp)
add_executable(PerfectWorldNeighbourhoodPlanTests Tests/NeighbourhoodPlanTests.cpp)
target_link_libraries(PerfectWorldNeighbourhoodPlanTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNeighbourhoodPlanTests COMMAND PerfectWorldNeighbourhoodPlanTests)

# R66: tailor dialogue and life/work coverage. Shared registrations are in R6-06_notes.md.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationTailor.cpp)
add_executable(PerfectWorldTailorLifeTests Tests/TailorLifeTests.cpp)
target_link_libraries(PerfectWorldTailorLifeTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTailorLifeTests COMMAND PerfectWorldTailorLifeTests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.satyajit_dutta.json)

# R6-07: school planning/arrival through the world reducer; existing attendance/day-loop persistence.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldSchoolDay.cpp)
add_executable(PerfectWorldWorldSchoolDayTests Tests/WorldSchoolDayTests.cpp)
target_link_libraries(PerfectWorldWorldSchoolDayTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldSchoolDayTests COMMAND PerfectWorldWorldSchoolDayTests ${CMAKE_SOURCE_DIR}/Data/Content)

# R62: shared, read-only save-slot facts for title and load presentations.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/SaveSlotSummary.cpp)
add_executable(PerfectWorldSaveSlotSummaryTests Tests/SaveSlotSummaryTests.cpp)
target_link_libraries(PerfectWorldSaveSlotSummaryTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSaveSlotSummaryTests COMMAND PerfectWorldSaveSlotSummaryTests)

# R61: the last three side frontages and explicit 26 -> 29 door migration.
add_executable(PerfectWorldDoorsRoster29Tests Tests/DoorsRoster29Tests.cpp)
target_link_libraries(PerfectWorldDoorsRoster29Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorsRoster29Tests COMMAND PerfectWorldDoorsRoster29Tests)

# F3: quest log projection (Today, Promises, Discoveries), derived from authoritative state; no new persisted state.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/QuestLog.cpp)
add_executable(PerfectWorldQuestLogTests Tests/QuestLogTests.cpp)
target_link_libraries(PerfectWorldQuestLogTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldQuestLogTests COMMAND PerfectWorldQuestLogTests ${CMAKE_SOURCE_DIR}/Data/Content)

# F5: the calling bell. Header-only portable rules (DoorBell.h) over the core's own knock and passage; no roster or save change.
add_executable(PerfectWorldDoorBellTests Tests/DoorBellTests.cpp)
target_link_libraries(PerfectWorldDoorBellTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldDoorBellTests COMMAND PerfectWorldDoorBellTests)

# F2: the lane map projection and map view arithmetic behind the minimap and the full-screen map (portable; Unreal draws what these return).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/LaneMap.cpp
    Source/PerfectWorldCore/Private/LaneMapQuery.cpp
    Source/PerfectWorldCore/Private/LaneMapView.cpp)
add_executable(PerfectWorldLaneMapTests Tests/LaneMapTests.cpp)
target_link_libraries(PerfectWorldLaneMapTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneMapTests COMMAND PerfectWorldLaneMapTests)
add_executable(PerfectWorldLaneMapViewTests Tests/LaneMapViewTests.cpp)
target_link_libraries(PerfectWorldLaneMapViewTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneMapViewTests COMMAND PerfectWorldLaneMapViewTests)

# R81: frozen commerce contract, atomic rules and deterministic allowance/receipts.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/Commerce.cpp)
add_executable(PerfectWorldCommerceTests Tests/CommerceTests.cpp)
target_link_libraries(PerfectWorldCommerceTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCommerceTests COMMAND PerfectWorldCommerceTests)

# R75: transient calendar-driven ambient cohorts; no persistent RNG or save changes.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/AmbientCrowd.cpp)
add_executable(PerfectWorldAmbientCrowdTests Tests/AmbientCrowdTests.cpp)
target_link_libraries(PerfectWorldAmbientCrowdTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAmbientCrowdTests COMMAND PerfectWorldAmbientCrowdTests
    ${CMAKE_SOURCE_DIR}/Data/Content/calendar/calendar.nabapara_2042_43.json)

# R72: transient seeded Kolkata traffic, crossing/occupancy safety and fair junction service.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/NeighbourhoodTraffic.cpp)
add_executable(PerfectWorldNeighbourhoodTrafficTests Tests/NeighbourhoodTrafficTests.cpp)
target_link_libraries(PerfectWorldNeighbourhoodTrafficTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldNeighbourhoodTrafficTests COMMAND PerfectWorldNeighbourhoodTrafficTests)

# R65: the two lane-end masses opened as public halls (community hall west, market hall east); doorless archways, no roster or save change.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/LaneEndLayouts.cpp
    Source/PerfectWorldCore/Private/LaneEndHallCommunity.cpp
    Source/PerfectWorldCore/Private/LaneEndHallMarket.cpp)
add_executable(PerfectWorldLaneEndLayoutsTests Tests/LaneEndLayoutsTests.cpp)
target_link_libraries(PerfectWorldLaneEndLayoutsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLaneEndLayoutsTests COMMAND PerfectWorldLaneEndLayoutsTests)
# R6-04: the two remaining private homes get a resident each (Madhabi Das, alley house; Arup Basu, stair flats).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ConversationResidentsR6.cpp)
add_executable(PerfectWorldResidentsR6Tests Tests/ResidentsR6Tests.cpp)
target_include_directories(PerfectWorldResidentsR6Tests PRIVATE Source/PerfectWorldCore/Private)
target_link_libraries(PerfectWorldResidentsR6Tests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldResidentsR6Tests COMMAND PerfectWorldResidentsR6Tests
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.madhabi_das.json
    ${CMAKE_SOURCE_DIR}/Data/Content/npc_schedule/npc_schedule.arup_basu.json)
# R83: reducer commerce/service inputs, every time path and atomic refusals; save/hash remain R8-04's.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldCommerce.cpp)
add_executable(PerfectWorldWorldCommerceTests Tests/WorldCommerceTests.cpp)
target_link_libraries(PerfectWorldWorldCommerceTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldCommerceTests COMMAND PerfectWorldWorldCommerceTests)

# R82: authored commerce items, catalogues, funding and soft keeper unavailability.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/CommerceContent.cpp)
add_executable(PerfectWorldCommerceContentTests Tests/CommerceContentTests.cpp)
target_link_libraries(PerfectWorldCommerceContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCommerceContentTests COMMAND PerfectWorldCommerceContentTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P2C: frozen Phase 2 school/tower contracts. This is the single appended block.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/SchoolSessions.cpp
    Source/PerfectWorldCore/Private/SchoolWork.cpp
    Source/PerfectWorldCore/Private/SchoolLife.cpp
    Source/PerfectWorldCore/Private/SchoolWeek.cpp
    Source/PerfectWorldCore/Private/TowerSession.cpp)
foreach(P2C_SYSTEM SchoolSessions SchoolWork SchoolLife SchoolWeek TowerSession)
    add_executable(PerfectWorld${P2C_SYSTEM}Tests Tests/${P2C_SYSTEM}Tests.cpp)
    target_link_libraries(PerfectWorld${P2C_SYSTEM}Tests PRIVATE PerfectWorldCore)
    add_test(NAME PerfectWorld${P2C_SYSTEM}Tests COMMAND PerfectWorld${P2C_SYSTEM}Tests ${CMAKE_SOURCE_DIR}/Data/Content)
endforeach()

# P2 A1: the timetable and lesson catalogue (school_lesson content kind, today's school-day projection).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/SchoolLessonContent.cpp
    Source/PerfectWorldCore/Private/SchoolLessonDayView.cpp)
add_executable(PerfectWorldSchoolLessonContentTests Tests/SchoolLessonContentTests.cpp)
target_link_libraries(PerfectWorldSchoolLessonContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolLessonContentTests COMMAND PerfectWorldSchoolLessonContentTests ${CMAKE_SOURCE_DIR}/Data/Content ${CMAKE_SOURCE_DIR}/Data/Text/en/phase2_a1.json)
# R84: commerce persistence (pw.commerce/1, schema 10, hash 7), legacy authentication and household migration.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldSaveCommerce.cpp)
add_executable(PerfectWorldWorldSaveCommerceTests Tests/WorldSaveCommerceTests.cpp Tests/WorldSaveCommerceFixtureTests.cpp)
target_link_libraries(PerfectWorldWorldSaveCommerceTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldWorldSaveCommerceTests PRIVATE PW_COMMERCE_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldWorldSaveCommerceTests COMMAND PerfectWorldWorldSaveCommerceTests)
add_executable(PerfectWorldWorldHashCommerceTests Tests/WorldHashCommerceTests.cpp)
target_link_libraries(PerfectWorldWorldHashCommerceTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldWorldHashCommerceTests PRIVATE PW_COMMERCE_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldWorldHashCommerceTests COMMAND PerfectWorldWorldHashCommerceTests)

# S01: deterministic content manifest, diffing and pwcontent check-manifest gate.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ContentManifest.cpp)
add_executable(PerfectWorldContentManifestTests Tests/ContentManifestTests.cpp)
target_link_libraries(PerfectWorldContentManifestTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldContentManifestTests COMMAND PerfectWorldContentManifestTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_test(NAME PerfectWorldContentManifestData COMMAND pwcontent check-manifest ${CMAKE_SOURCE_DIR}/Data/Content)


# R91: frozen Awakening inputs/state contract and exactly-once genuine activity credits.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/AwakeningInputs.cpp)
add_executable(PerfectWorldAwakeningInputsTests Tests/AwakeningInputsTests.cpp)
target_link_libraries(PerfectWorldAwakeningInputsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldAwakeningInputsTests COMMAND PerfectWorldAwakeningInputsTests ${CMAKE_SOURCE_DIR}/Data/Content)

# R95: scheduled countdown boundary, fixed-deadline make-up handoff and optional practice.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldCountdown.cpp)
add_executable(PerfectWorldWorldCountdownTests Tests/WorldCountdownTests.cpp)
target_link_libraries(PerfectWorldWorldCountdownTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldCountdownTests COMMAND PerfectWorldWorldCountdownTests ${CMAKE_SOURCE_DIR}/Data/Content)
# R92: supervised tutorial situations, recovery, safe withdrawal, make-up and atomic grant.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/TutorialDungeon.cpp)
add_executable(PerfectWorldTutorialDungeonTests Tests/TutorialDungeonTests.cpp)
target_link_libraries(PerfectWorldTutorialDungeonTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTutorialDungeonTests COMMAND PerfectWorldTutorialDungeonTests ${CMAKE_SOURCE_DIR}/Data/Content)

# R93: authored tutorial content, registry schema and complete text-reference validation.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/ContentTutorialSchemas.cpp
    Source/PerfectWorldCore/Private/TutorialContent.cpp)
add_executable(PerfectWorldTutorialContentTests Tests/TutorialContentTests.cpp)
target_link_libraries(PerfectWorldTutorialContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTutorialContentTests COMMAND PerfectWorldTutorialContentTests
    ${CMAKE_SOURCE_DIR}/Data/Content ${CMAKE_SOURCE_DIR}/Data/Text/en/tutorial.awakening.json)

# Phase 2 A4 (Gemini Argon): teachers, classmates and home obligations - school_scene content.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/SchoolLifeContent.cpp)
add_executable(PerfectWorldSchoolLifeContentTests Tests/SchoolLifeContentTests.cpp)
target_link_libraries(PerfectWorldSchoolLifeContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolLifeContentTests COMMAND PerfectWorldSchoolLifeContentTests
    ${CMAKE_SOURCE_DIR}/Data/Content ${CMAKE_SOURCE_DIR}/Data/Text/en/phase2_a4.json)

# Phase 2 A7 (Gemini Argon): tower scenario content - tower_scenario.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/TowerScenarioContent.cpp
    Source/PerfectWorldCore/Private/TowerScenarioSchema.cpp)
add_executable(PerfectWorldTowerScenarioContentTests Tests/TowerScenarioContentTests.cpp)
target_link_libraries(PerfectWorldTowerScenarioContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTowerScenarioContentTests COMMAND PerfectWorldTowerScenarioContentTests
    ${CMAKE_SOURCE_DIR}/Data/Content/tower_scenario ${CMAKE_SOURCE_DIR}/Data/Text/en/phase2_a7.json)

# A8: playable follow-ups after every tower outcome (school_followup content).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/SchoolFollowupContent.cpp)
add_executable(PerfectWorldSchoolFollowupContentTests Tests/SchoolFollowupContentTests.cpp)
target_link_libraries(PerfectWorldSchoolFollowupContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolFollowupContentTests
    COMMAND PerfectWorldSchoolFollowupContentTests ${CMAKE_SOURCE_DIR}/Data/Content)
# Crowd voices: every anonymous exchange key is authored in Data/Text/en/ambient.crowd.json.
add_executable(PerfectWorldCrowdVoicesTests Tests/CrowdVoicesTests.cpp)
target_link_libraries(PerfectWorldCrowdVoicesTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCrowdVoicesTests COMMAND PerfectWorldCrowdVoicesTests ${CMAKE_SOURCE_DIR}/Data/Text/en/ambient.crowd.json)

# S04: Phase 2 school commands through WorldSim, and pw.school/1 persistence (save schema 11, hash 8).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/WorldSchool.cpp
    Source/PerfectWorldCore/Private/WorldSchoolWeek.cpp
    Source/PerfectWorldCore/Private/WorldSaveSchool.cpp
    Source/PerfectWorldCore/Private/WorldSaveSchoolDecode.cpp
    Source/PerfectWorldCore/Private/WorldSaveSchoolRules.cpp)
add_executable(PerfectWorldWorldSchoolTests Tests/WorldSchoolTests.cpp)
target_link_libraries(PerfectWorldWorldSchoolTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldSchoolTests COMMAND PerfectWorldWorldSchoolTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldWorldSaveSchoolTests Tests/WorldSaveSchoolTests.cpp)
target_link_libraries(PerfectWorldWorldSaveSchoolTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldWorldSaveSchoolTests PRIVATE PW_SCHOOL_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldWorldSaveSchoolTests COMMAND PerfectWorldWorldSaveSchoolTests ${CMAKE_SOURCE_DIR}/Data/Content)

# R9-04: Awakening, tutorial and countdown through WorldSim; pw.awakening/1 persistence (save schema 12, hash 9).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/WorldAwakening.cpp
    Source/PerfectWorldCore/Private/WorldCountdownRoute.cpp
    Source/PerfectWorldCore/Private/WorldSaveAwakening.cpp
    Source/PerfectWorldCore/Private/WorldSaveAwakeningDecode.cpp
    Source/PerfectWorldCore/Private/WorldSaveAwakeningRules.cpp)
add_executable(PerfectWorldWorldAwakeningTests Tests/WorldAwakeningTests.cpp)
target_link_libraries(PerfectWorldWorldAwakeningTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldAwakeningTests COMMAND PerfectWorldWorldAwakeningTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldWorldSaveAwakeningTests Tests/WorldSaveAwakeningTests.cpp)
target_link_libraries(PerfectWorldWorldSaveAwakeningTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldWorldSaveAwakeningTests PRIVATE PW_AWAKENING_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldWorldSaveAwakeningTests COMMAND PerfectWorldWorldSaveAwakeningTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P32: school/routine learning adapters and bounded academic prior preparation.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LearningCredits.cpp)
add_executable(PerfectWorldLearningCreditsTests Tests/LearningCreditsTests.cpp)
target_link_libraries(PerfectWorldLearningCreditsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLearningCreditsTests COMMAND PerfectWorldLearningCreditsTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P3-03: attendance-required dates and shared ordinary-period eligibility.
add_executable(PerfectWorldSchoolCalendarEligibilityTests Tests/SchoolCalendarEligibilityTests.cpp)
target_link_libraries(PerfectWorldSchoolCalendarEligibilityTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolCalendarEligibilityTests
    COMMAND PerfectWorldSchoolCalendarEligibilityTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P34: authored homework briefs and pure calendar-boundary issuance (P3-04).
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/SchoolWorkBriefContent.cpp
    Source/PerfectWorldCore/Private/SchoolWorkIssuance.cpp)
add_executable(PerfectWorldSchoolWorkBriefContentTests Tests/SchoolWorkBriefContentTests.cpp)
target_link_libraries(PerfectWorldSchoolWorkBriefContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolWorkBriefContentTests COMMAND PerfectWorldSchoolWorkBriefContentTests
    ${CMAKE_SOURCE_DIR}/Data/Content ${CMAKE_SOURCE_DIR}/Data/Text/en/phase3_p304.json)
add_executable(PerfectWorldSchoolWorkIssuanceTests Tests/SchoolWorkIssuanceTests.cpp)
target_link_libraries(PerfectWorldSchoolWorkIssuanceTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolWorkIssuanceTests COMMAND PerfectWorldSchoolWorkIssuanceTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P311: read-only known standing commitments and authored evening-rota timing.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/KnownCommitments.cpp)
add_executable(PerfectWorldKnownCommitmentsTests Tests/KnownCommitmentsTests.cpp)
target_link_libraries(PerfectWorldKnownCommitmentsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldKnownCommitmentsTests COMMAND PerfectWorldKnownCommitmentsTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P37: atomic countdown commands and compulsory tutorial time boundaries; no save/hash format changes.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldCountdownCommands.cpp)
add_executable(PerfectWorldWorldCountdownCommandsTests Tests/WorldCountdownCommandsTests.cpp)
target_link_libraries(PerfectWorldWorldCountdownCommandsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldCountdownCommandsTests COMMAND PerfectWorldWorldCountdownCommandsTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P36: homework issuance, the creation seed and one learning-credit path routed through WorldSim; no save/hash format change.
add_executable(PerfectWorldWorldHomeworkIssuanceTests Tests/WorldHomeworkIssuanceTests.cpp)
target_link_libraries(PerfectWorldWorldHomeworkIssuanceTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldHomeworkIssuanceTests COMMAND PerfectWorldWorldHomeworkIssuanceTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldWorldLearningIntegrationTests Tests/WorldLearningIntegrationTests.cpp)
target_link_libraries(PerfectWorldWorldLearningIntegrationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldLearningIntegrationTests COMMAND PerfectWorldWorldLearningIntegrationTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P401: pure examination contract, complete route matrix and real-content exit coverage.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ExamContract.cpp)
add_executable(PerfectWorldExamContractTests Tests/ExamContractTests.cpp)
target_link_libraries(PerfectWorldExamContractTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldExamContractTests COMMAND PerfectWorldExamContractTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P314: compatibility recovery (awakening.recover) and homework reconciliation (school.work.reconcile); markers in the
# existing world flags, no save/hash format change.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/LegacyRecovery.cpp
    Source/PerfectWorldCore/Private/WorldLegacyRecovery.cpp)
add_executable(PerfectWorldLegacyRecoveryTests Tests/LegacyRecoveryTests.cpp)
target_link_libraries(PerfectWorldLegacyRecoveryTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldLegacyRecoveryTests PRIVATE PW_AWAKENING_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldLegacyRecoveryTests COMMAND PerfectWorldLegacyRecoveryTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldHomeworkReconcileTests Tests/HomeworkReconcileTests.cpp)
target_link_libraries(PerfectWorldHomeworkReconcileTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldHomeworkReconcileTests COMMAND PerfectWorldHomeworkReconcileTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P402: the examination as world state (tower.session.apply through WorldSim), save schema 13 / hash 10.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/WorldExam.cpp
    Source/PerfectWorldCore/Private/WorldExamSave.cpp)
add_executable(PerfectWorldWorldExamTests Tests/WorldExamTests.cpp)
target_link_libraries(PerfectWorldWorldExamTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldWorldExamTests COMMAND PerfectWorldWorldExamTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldWorldSaveExamTests Tests/WorldSaveExamTests.cpp)
target_link_libraries(PerfectWorldWorldSaveExamTests PRIVATE PerfectWorldCore)
target_compile_definitions(PerfectWorldWorldSaveExamTests PRIVATE PW_EXAM_FIXTURE_DIR="${CMAKE_SOURCE_DIR}/Tests/Fixtures")
add_test(NAME PerfectWorldWorldSaveExamTests COMMAND PerfectWorldWorldSaveExamTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P403: pure examination result reports, stable evidence reasons and authored next steps.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/ExamResult.cpp)
add_executable(PerfectWorldExamResultTests Tests/ExamResultTests.cpp)
target_link_libraries(PerfectWorldExamResultTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldExamResultTests COMMAND PerfectWorldExamResultTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P407U: saved optional bookings and paid follow-up attendance; existing save format.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldExamFollowup.cpp)
add_executable(PerfectWorldExamFollowupTests Tests/ExamFollowupTests.cpp)
target_link_libraries(PerfectWorldExamFollowupTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldExamFollowupTests COMMAND PerfectWorldExamFollowupTests ${CMAKE_SOURCE_DIR}/Data/Content)
# P405: production tower runners and real-content examination integration.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/TowerRunnerContent.cpp)
add_executable(PerfectWorldTowerRunnerContentTests Tests/TowerRunnerContentTests.cpp)
target_link_libraries(PerfectWorldTowerRunnerContentTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldTowerRunnerContentTests COMMAND PerfectWorldTowerRunnerContentTests ${CMAKE_SOURCE_DIR}/Data/Content)

# P409: the examination's remaining rules: annual sittings to age twenty, the late-entry window, transition events.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/WorldExamSittings.cpp)
add_executable(PerfectWorldExamSittingsTests Tests/WorldExamSittingsTests.cpp)
target_link_libraries(PerfectWorldExamSittingsTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldExamSittingsTests COMMAND PerfectWorldExamSittingsTests ${CMAKE_SOURCE_DIR}/Data/Content)
# WO-1: the city's compass and map projection (Docs/KOLKATA_CITY_PLAN.md section 3).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/CityFrame.cpp)
add_executable(PerfectWorldCityFrameTests Tests/CityFrameTests.cpp)
target_link_libraries(PerfectWorldCityFrameTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCityFrameTests COMMAND PerfectWorldCityFrameTests)
# P406B: production examination bindings and pause handoff, without an Unreal map.
add_executable(PerfectWorldP406BExaminationTests Tests/P406BExaminationTests.cpp)
target_include_directories(PerfectWorldP406BExaminationTests PRIVATE Source/PerfectWorld/Private)
target_link_libraries(PerfectWorldP406BExaminationTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldP406BExaminationTests COMMAND PerfectWorldP406BExaminationTests ${CMAKE_SOURCE_DIR}/Data/Content)

# WO-3: reader of the real Kolkata map tiles (KolkataGeo/tiles, written by Tools/Geo/pack.py).
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/CityPack.cpp)
add_executable(PerfectWorldCityPackTests Tests/CityPackTests.cpp)
target_link_libraries(PerfectWorldCityPackTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCityPackTests COMMAND PerfectWorldCityPackTests ${CMAKE_SOURCE_DIR}/KolkataGeo/tiles)

# WO-2: walkable geometry of a map tile (ground, houses, streets, bridges, collision), without Unreal.
target_sources(PerfectWorldCore PRIVATE
    Source/PerfectWorldCore/Private/CityTile.cpp
    Source/PerfectWorldCore/Private/CityTileBuildings.cpp
    Source/PerfectWorldCore/Private/CityTileClearance.cpp
    Source/PerfectWorldCore/Private/CityTileContext.cpp
    Source/PerfectWorldCore/Private/CityTileDecks.cpp
    Source/PerfectWorldCore/Private/CityTileGround.cpp
    Source/PerfectWorldCore/Private/CityTilePlane.cpp
    Source/PerfectWorldCore/Private/CityTileWorks.cpp)
foreach(city_tile_test CityTileTests CityTileWalkTests)
    add_executable(PerfectWorld${city_tile_test} Tests/${city_tile_test}.cpp)
    target_link_libraries(PerfectWorld${city_tile_test} PRIVATE PerfectWorldCore)
    add_test(NAME PerfectWorld${city_tile_test} COMMAND PerfectWorld${city_tile_test} ${CMAKE_SOURCE_DIR}/KolkataGeo/tiles
        ${CMAKE_SOURCE_DIR}/Data/Content/city_site/city_site.kolkata.json.draft)
endforeach()
# Optional, for a new map area before it is baked: the same checks over every tile of any pack folder (minutes, not part of the normal suite).
set(PERFECTWORLD_CITY_PACKS "" CACHE PATH "Folder of map tiles (*.pwtile) for the city tile sweep")
if(PERFECTWORLD_CITY_PACKS)
    foreach(city_tile_test CityTileTests CityTileWalkTests)
        add_test(NAME PerfectWorld${city_tile_test}Sweep COMMAND PerfectWorld${city_tile_test} ${PERFECTWORLD_CITY_PACKS}
            ${CMAKE_SOURCE_DIR}/Data/Content/city_site/city_site.kolkata.json.draft sweep)
    endforeach()
endif()

# SP-2: the portable life timeline (2043 frozen, 2044 as the owner confirmed). Nothing else reads it yet; no save/hash format change.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/LifeTimeline.cpp)
add_executable(PerfectWorldLifeTimelineTests Tests/LifeTimelineTests.cpp)
target_link_libraries(PerfectWorldLifeTimelineTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldLifeTimelineTests COMMAND PerfectWorldLifeTimelineTests ${CMAKE_SOURCE_DIR}/Data/Content)

# SP-5: levels, class sheets, the class offer and the Tower's defeat table; 24 classes as data. Pure rules; no save, hash or world state.
target_sources(PerfectWorldCore PRIVATE
  Source/PerfectWorldCore/Private/ClassContent.cpp
  Source/PerfectWorldCore/Private/ContentAwakenedClassSchemas.cpp
  Source/PerfectWorldCore/Private/ClassProgress.cpp
  Source/PerfectWorldCore/Private/ClassSheet.cpp
  Source/PerfectWorldCore/Private/ClassOffer.cpp
  Source/PerfectWorldCore/Private/TowerDefeat.cpp)
foreach(sp5_test ClassProgress ClassOffer)
  add_executable(PerfectWorld${sp5_test}Tests Tests/${sp5_test}Tests.cpp)
  target_link_libraries(PerfectWorld${sp5_test}Tests PRIVATE PerfectWorldCore)
  add_test(NAME PerfectWorld${sp5_test}Tests COMMAND PerfectWorld${sp5_test}Tests ${CMAKE_SOURCE_DIR}/Data/Content
           ${CMAKE_SOURCE_DIR}/Tests/Fixtures/ClassProgress/class_growth_vectors.txt)
endforeach()

# RENEWED KOLKATA: colours, railings, shops and signs of a house, picked by its stable seed. Pictures only; no save, hash or rule reads it.
target_sources(PerfectWorldCore PRIVATE Source/PerfectWorldCore/Private/RenewStyle.cpp)
add_executable(PerfectWorldRenewStyleTests Tests/RenewStyleTests.cpp)
target_link_libraries(PerfectWorldRenewStyleTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldRenewStyleTests COMMAND PerfectWorldRenewStyleTests
    ${CMAKE_SOURCE_DIR}/Data/Content/city_style/city_style.kolkata_renewed.json.draft ${CMAKE_SOURCE_DIR}/Tools/Art/surfaces_renew.json)

# Schools the player can choose, who they admit and their campuses (Docs/SCHOOLS.md).
add_executable(pwcampus Tools/CampusPlan/main.cpp)
target_link_libraries(pwcampus PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCampusPlanData COMMAND pwcampus check ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldSchoolDirectoryTests Tests/SchoolDirectoryTests.cpp)
target_link_libraries(PerfectWorldSchoolDirectoryTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldSchoolDirectoryTests COMMAND PerfectWorldSchoolDirectoryTests ${CMAKE_SOURCE_DIR}/Data/Content)
add_executable(PerfectWorldCampusPlanTests Tests/CampusPlanTests.cpp)
target_link_libraries(PerfectWorldCampusPlanTests PRIVATE PerfectWorldCore)
add_test(NAME PerfectWorldCampusPlanTests COMMAND PerfectWorldCampusPlanTests ${CMAKE_SOURCE_DIR}/Data/Content)
