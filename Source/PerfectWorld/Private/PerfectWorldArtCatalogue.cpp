#include "PerfectWorldArtCatalogue.h"

namespace PWArt
{
namespace
{
constexpr EPiecePivot AcWall = EPiecePivot::Wall;
constexpr EPiecePivot AcFloor = EPiecePivot::Floor;
constexpr EPiecePivot AcCeil = EPiecePivot::Ceiling;
constexpr EPiecePivot AcVehicle = EPiecePivot::Vehicle;

// Nominal sizes are the envelopes the pieces were briefed with (Tools/Art/KIT_RULES.md), not their mesh bounds: a window's sunshade or a
// bed's bolster may stand a little outside. A trailing _static is a vehicle with its wheels on.
constexpr FPieceSpec AcPieces[] = {
    // Openings, balconies and roof line.
    {TEXT("kit.window.plain_dusk"), 120.0, 46.0, 135.0, AcWall},
    {TEXT("kit.window.plain_lit"), 120.0, 46.0, 135.0, AcWall},
    {TEXT("kit.window.shuttered_dusk"), 120.0, 46.0, 135.0, AcWall},
    {TEXT("kit.window.shuttered_lit"), 120.0, 46.0, 135.0, AcWall},
    {TEXT("kit.window.shutters_closed"), 120.0, 46.0, 135.0, AcWall},
    {TEXT("kit.balcony.iron"), 176.0, 100.0, 100.0, AcWall},
    {TEXT("kit.door.balcony_louvred"), 90.0, 9.0, 210.0, AcWall},
    {TEXT("kit.wall.window_ac"), 60.0, 36.0, 45.0, EPiecePivot::WallTop},
    {TEXT("kit.roof.water_tank"), 130.0, 130.0, 160.0, AcFloor},
    // Facade.
    {TEXT("kit.facade.shutter_closed_a"), 260.0, 12.0, 235.0, AcWall},
    {TEXT("kit.facade.shutter_closed_b"), 220.0, 12.0, 235.0, AcWall},
    {TEXT("kit.facade.house_door_double"), 110.0, 16.0, 223.0, AcWall},
    {TEXT("kit.facade.house_door_single"), 104.0, 9.0, 217.0, AcWall},
    {TEXT("kit.facade.door_leaf_panel"), 90.0, 4.0, 210.0, EPiecePivot::Hinge},
    {TEXT("kit.facade.door_leaf_flush"), 90.0, 4.0, 210.0, EPiecePivot::Hinge},
    {TEXT("kit.facade.window_barred"), 124.0, 9.0, 123.0, AcWall},
    {TEXT("kit.facade.window_far"), 120.0, 5.0, 135.0, AcWall},
    {TEXT("kit.facade.window_strip_far"), 160.0, 2.0, 120.0, AcWall},
    {TEXT("kit.facade.cornice_200"), 200.0, 14.0, 22.0, AcWall},
    {TEXT("kit.facade.floor_band_200"), 200.0, 5.0, 12.0, AcWall},
    {TEXT("kit.facade.coping_200"), 200.0, 26.0, 10.0, AcFloor},
    {TEXT("kit.facade.plinth_200"), 200.0, 4.0, 75.0, AcWall},
    {TEXT("kit.facade.drain_pipe_300"), 11.0, 11.0, 300.0, AcWall},
    {TEXT("kit.facade.roof_stair_room"), 260.0, 240.0, 235.0, AcFloor},
    {TEXT("kit.facade.roof_aerial"), 70.0, 4.0, 260.0, AcFloor},
    {TEXT("kit.facade.sign_board_300"), 300.0, 8.0, 44.0, AcWall},
    {TEXT("kit.facade.sign_board_144"), 144.0, 6.0, 40.0, AcWall},
    {TEXT("kit.facade.blade_sign"), 5.0, 62.0, 47.0, AcWall},
    {TEXT("kit.facade.awning_canvas_220"), 220.0, 125.0, 274.0, AcWall},
    {TEXT("kit.facade.awning_canvas_260"), 260.0, 125.0, 274.0, AcWall},
    {TEXT("kit.facade.awning_canvas_300"), 300.0, 125.0, 274.0, AcWall},
    {TEXT("kit.facade.shop_canopy_tin_260"), 260.0, 110.0, 264.0, AcWall},
    // Street furniture. A pole's cross-arm runs along its front face.
    {TEXT("kit.street.pole_power"), 150.0, 28.0, 900.0, AcFloor},
    {TEXT("kit.street.pole_transformer"), 150.0, 28.0, 900.0, AcFloor},
    {TEXT("kit.street.pole_tram"), 28.0, 28.0, 900.0, AcFloor},
    {TEXT("kit.street.lamp_post"), 24.0, 24.0, 600.0, AcFloor},
    {TEXT("kit.street.bamboo_post"), 12.0, 12.0, 300.0, AcFloor},
    {TEXT("kit.street.bench_street"), 180.0, 42.0, 88.0, AcFloor},
    {TEXT("kit.street.bus_shelter"), 300.0, 160.0, 262.0, AcFloor},
    {TEXT("kit.street.route_post"), 10.0, 10.0, 300.0, AcFloor},
    {TEXT("kit.street.notice_board"), 160.0, 10.0, 214.0, AcFloor},
    {TEXT("kit.street.compound_wall_200"), 200.0, 25.0, 220.0, AcFloor},
    {TEXT("kit.street.road_end_board"), 100.0, 40.0, 110.0, AcFloor},
    {TEXT("kit.street.hazard_sign_460"), 460.0, 12.0, 190.0, AcFloor},
    {TEXT("kit.street.tea_stall"), 200.0, 110.0, 230.0, AcFloor},
    {TEXT("kit.street.vendor_stall"), 200.0, 110.0, 230.0, AcFloor},
    {TEXT("kit.street.handcart"), 240.0, 104.0, 62.0, AcFloor},
    {TEXT("kit.street.bunting_line_300"), 300.0, 4.0, 40.0, EPiecePivot::Line},
    {TEXT("kit.street.wire_bundle_300"), 300.0, 6.0, 20.0, EPiecePivot::Line},
    {TEXT("kit.street.laundry_line_200"), 200.0, 10.0, 90.0, EPiecePivot::Line},
    // Trees and plants: scanned models, see AcScans below.
    {TEXT("kit.tree.street_a"), 240.0, 240.0, 560.0, AcFloor},
    {TEXT("kit.tree.street_b"), 240.0, 240.0, 560.0, AcFloor},
    {TEXT("kit.plant.pot_a"), 44.0, 44.0, 99.0, AcFloor},
    {TEXT("kit.plant.pot_b"), 36.0, 36.0, 76.0, AcFloor},
    // Vehicles: length, width, height.
    {TEXT("kit.vehicle.taxi_static"), 435.0, 165.0, 155.0, AcVehicle},
    {TEXT("kit.vehicle.scooter"), 183.0, 69.0, 113.0, AcVehicle},
    {TEXT("kit.vehicle.scooter_teal"), 183.0, 69.0, 113.0, AcVehicle},
    {TEXT("kit.vehicle.auto_rickshaw_static"), 264.0, 124.0, 170.0, AcVehicle},
    {TEXT("kit.vehicle.cycle_rickshaw"), 334.0, 92.0, 148.0, AcVehicle},
    // Home. The user stands in front.
    {TEXT("kit.home.divan"), 150.0, 70.0, 85.0, AcFloor},
    {TEXT("kit.home.dining_table"), 120.0, 70.0, 76.0, AcFloor},
    {TEXT("kit.home.dining_chair"), 38.0, 38.0, 90.0, AcFloor},
    {TEXT("kit.home.almirah_steel"), 100.0, 60.0, 180.0, AcFloor},
    {TEXT("kit.home.wardrobe"), 120.0, 56.0, 185.0, AcFloor},
    {TEXT("kit.home.bed_single"), 90.0, 190.0, 56.0, AcFloor},
    {TEXT("kit.home.study_desk"), 140.0, 56.0, 76.0, AcFloor},
    {TEXT("kit.home.desk_chair"), 42.0, 42.0, 90.0, AcFloor},
    {TEXT("kit.home.bookshelf"), 100.0, 25.0, 120.0, AcFloor},
    {TEXT("kit.home.shoe_rack"), 90.0, 34.0, 38.0, AcFloor},
    {TEXT("kit.home.bag_hook_rail"), 65.0, 18.0, 58.0, AcWall},
    {TEXT("kit.home.school_bag"), 30.0, 15.0, 45.0, AcWall},
    {TEXT("kit.home.washing_machine"), 60.0, 52.0, 85.0, AcFloor},
    {TEXT("kit.home.water_pot_stand"), 42.0, 55.0, 115.0, AcFloor},
    {TEXT("kit.home.kitchen_counter"), 329.0, 61.0, 90.0, AcFloor},
    {TEXT("kit.home.cabinet_low"), 184.0, 62.0, 90.0, AcFloor},
    {TEXT("kit.home.fridge"), 90.0, 62.0, 175.0, AcFloor},
    {TEXT("kit.home.basin_wall"), 50.0, 38.0, 165.0, AcWall},
    {TEXT("kit.home.toilet"), 34.0, 73.0, 95.0, AcFloor},
    {TEXT("kit.home.shower_set"), 12.0, 16.0, 203.0, AcWall},
    {TEXT("kit.home.bucket_mug"), 30.0, 30.0, 38.0, AcFloor},
    {TEXT("kit.home.ceiling_fan"), 140.0, 140.0, 34.0, AcCeil},
    {TEXT("kit.home.ceiling_light_round"), 22.0, 22.0, 8.0, AcCeil},
    {TEXT("kit.home.rug"), 200.0, 90.0, 1.0, AcFloor},
    {TEXT("kit.home.doormat"), 70.0, 40.0, 1.0, AcFloor},
    {TEXT("kit.home.photo_frame"), 60.0, 4.0, 40.0, AcWall},
    {TEXT("kit.home.newspaper_folded"), 40.0, 32.0, 1.8, AcFloor},
    {TEXT("kit.home.cricket_bat"), 12.0, 6.0, 85.0, AcFloor},
    {TEXT("kit.home.tiffin_box"), 26.0, 26.0, 25.0, AcFloor},
    // The opening homes finished: joinery, room trim and small things (Tools/Art/blender/kit_homeroom.py), and the court behind them.
    {TEXT("kit.homeroom.shelf_books"), 120.0, 17.0, 98.0, AcWall},
    {TEXT("kit.homeroom.window_set"), 130.0, 30.0, 145.0, AcWall},
    {TEXT("kit.homeroom.window_glass"), 111.0, 1.0, 135.0, AcWall},
    {TEXT("kit.homeroom.window_vent"), 70.0, 30.0, 70.0, AcWall},
    {TEXT("kit.homeroom.window_vent_glass"), 51.0, 1.0, 60.0, AcWall},
    {TEXT("kit.homeroom.door_frame"), 104.0, 15.0, 217.0, AcFloor},
    {TEXT("kit.homeroom.door_frame_deep"), 104.0, 28.0, 217.0, AcFloor},
    {TEXT("kit.homeroom.door_leaf"), 90.0, 4.0, 210.0, EPiecePivot::Hinge},
    {TEXT("kit.homeroom.trim_sleeping"), 349.0, 432.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_living"), 589.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_entry"), 349.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_kitchen"), 348.0, 432.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_care_entry"), 475.0, 476.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_care_common"), 563.0, 476.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.trim_dormitory"), 789.0, 362.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.curtain_side"), 170.0, 19.0, 148.0, AcWall},
    {TEXT("kit.homeroom.bed_kantha"), 90.0, 190.0, 56.0, AcFloor},
    {TEXT("kit.homeroom.quilts_folded"), 57.0, 38.0, 17.0, AcFloor},
    {TEXT("kit.homeroom.almirah_blue"), 120.0, 56.0, 185.0, AcFloor},
    {TEXT("kit.homeroom.mat_reed"), 200.0, 95.0, 1.0, AcFloor},
    {TEXT("kit.homeroom.hanging_planter"), 44.0, 44.0, 128.0, AcCeil},
    {TEXT("kit.homeroom.desk_set"), 126.0, 40.0, 27.0, AcFloor},
    {TEXT("kit.homeroom.gamcha_chair"), 42.0, 42.0, 90.0, AcFloor},
    {TEXT("kit.homeroom.wall_lamp"), 16.0, 7.0, 16.0, AcWall},
    {TEXT("kit.homeroom.hooks_tote"), 41.0, 13.0, 76.0, AcWall},
    {TEXT("kit.homeroom.picture_flower"), 42.0, 2.0, 54.0, AcWall},
    {TEXT("kit.homeroom.picture_dome"), 46.0, 2.0, 56.0, AcWall},
    {TEXT("kit.homeroom.picture_river"), 62.0, 2.0, 46.0, AcWall},
    {TEXT("kit.homeroom.picture_child"), 30.0, 1.0, 30.0, AcWall},
    {TEXT("kit.homeroom.nightstand"), 28.0, 32.0, 50.0, AcFloor},
    {TEXT("kit.homeroom.basket_stool"), 44.0, 44.0, 44.0, AcFloor},
    {TEXT("kit.homeroom.plant_pot"), 39.0, 48.0, 29.0, AcFloor},
    {TEXT("kit.homeroom.kitchen_shelf"), 300.0, 34.0, 65.0, AcWall},
    {TEXT("kit.homeroom.kettle_brass"), 25.0, 19.0, 26.0, AcFloor},
    {TEXT("kit.homeroom.veg_basket"), 47.0, 32.0, 17.0, AcFloor},
    {TEXT("kit.homeroom.shoe_rack_small"), 67.0, 34.0, 58.0, AcFloor},
    {TEXT("kit.homeroom.bookcase_tall"), 104.0, 43.0, 178.0, AcFloor},
    {TEXT("kit.homeroom.water_stand_small"), 41.0, 34.0, 119.0, AcFloor},
    {TEXT("kit.homeroom.towel_rail"), 180.0, 9.0, 56.0, AcWall},
    {TEXT("kit.homeroom.board_cork"), 114.0, 2.0, 64.0, AcWall},
    {TEXT("kit.homeroom.week_chart"), 92.0, 2.0, 67.0, AcWall},
    {TEXT("kit.homeroom.key_box"), 30.0, 4.0, 30.0, AcWall},
    {TEXT("kit.homeroom.clock_wall"), 30.0, 3.0, 30.0, AcWall},
    {TEXT("kit.homeroom.table_spread"), 172.0, 35.0, 24.0, AcFloor},
    {TEXT("kit.homeroom.study_things_1"), 77.0, 39.0, 18.0, AcFloor},
    {TEXT("kit.homeroom.study_things_2"), 76.0, 38.0, 19.0, AcFloor},
    {TEXT("kit.homeroom.desk_lamp"), 16.0, 25.0, 38.0, AcFloor},
    {TEXT("kit.homeroom.lamp_porch"), 16.0, 15.0, 18.0, AcWall},
    {TEXT("kit.homeroom.board_children"), 220.0, 7.0, 36.0, AcWall},
    {TEXT("kit.homeroom.pendant_cane"), 45.0, 45.0, 82.0, AcCeil},
    {TEXT("kit.homeroom.sconce_globe"), 15.0, 20.0, 25.0, AcWall},
    {TEXT("kit.homeroom.textile_tree"), 114.0, 4.0, 103.0, AcWall},
    {TEXT("kit.homeroom.textile_abstract"), 144.0, 4.0, 133.0, AcWall},
    {TEXT("kit.homeroom.vase_flowers"), 27.0, 30.0, 45.0, AcFloor},
    {TEXT("kit.homeroom.cushions_divan"), 114.0, 64.0, 91.0, AcFloor},
    {TEXT("kit.homeroom.curtain_print"), 197.0, 12.0, 192.0, AcWall},
    {TEXT("kit.homeroom.mirror_shelf"), 46.0, 12.0, 72.0, AcWall},
    {TEXT("kit.homeroom.table_runner"), 124.0, 34.0, 20.0, AcFloor},
    {TEXT("kit.homeroom.soap_dish"), 11.0, 11.0, 3.0, AcFloor},
    {TEXT("kit.homeroom.tumbler_brush"), 8.0, 7.0, 17.0, AcFloor},
    {TEXT("kit.homeroom.skin_living_3"), 589.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.skin_living_4"), 589.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.skin_sleeping_3"), 349.0, 432.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.skin_sleeping_4"), 349.0, 432.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.skin_entry_3"), 349.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.skin_entry_4"), 349.0, 406.0, 274.0, AcFloor},
    {TEXT("kit.homeroom.durrie_hall"), 290.0, 179.0, 1.0, AcFloor},
    {TEXT("kit.homeroom.durrie_dining"), 240.0, 179.0, 1.0, AcFloor},
    {TEXT("kit.homeroom.rug_jute"), 300.0, 201.0, 1.0, AcFloor},
    {TEXT("kit.homeroom.clock_hour"), 1.0, 1.0, 8.0, AcWall},
    {TEXT("kit.homeroom.clock_minute"), 1.0, 1.0, 12.0, AcWall},
    {TEXT("kit.home.ceiling_fan_body"), 27.0, 27.0, 34.0, AcCeil},
    {TEXT("kit.home.ceiling_fan_blades"), 140.0, 140.0, 34.0, AcCeil},
    {TEXT("kit.home.window_curtain_pair"), 130.0, 10.0, 150.0, AcWall},
    {TEXT("kit.home.switchboard"), 18.0, 5.0, 12.0, AcWall},
    {TEXT("kit.homecourt.house_ochre"), 1200.0, 600.0, 1140.0, AcFloor},
    {TEXT("kit.homecourt.house_rose"), 1100.0, 600.0, 1140.0, AcFloor},
    {TEXT("kit.homecourt.garden_wall"), 500.0, 36.0, 136.0, AcFloor},
    {TEXT("kit.homecourt.pots"), 296.0, 88.0, 114.0, AcFloor},
    {TEXT("kit.mahakaran.tree_small"), 420.0, 540.0, 541.0, AcFloor},
    {TEXT("kit.renewtrees.neem_l0"), 920.0, 870.0, 981.0, AcFloor},
    {TEXT("kit.mahakaran.bush_round"), 100.0, 100.0, 90.0, AcFloor},
    {TEXT("kit.mahakaran.bush_low"), 100.0, 100.0, 60.0, AcFloor},
    {TEXT("kit.mahakaran.bush_flower"), 100.0, 100.0, 80.0, AcFloor},
    // Shops, halls and the children's home. Shop pieces are named after the interior kit's furniture ids.
    {TEXT("kit.shop.bench_hall"), 240.0, 45.0, 45.0, AcFloor},
    {TEXT("kit.shop.stool_wood"), 40.0, 40.0, 48.0, AcFloor},
    {TEXT("kit.shop.table_wood"), 90.0, 60.0, 75.0, AcFloor},
    {TEXT("kit.shop.chair_wood"), 40.0, 40.0, 46.0, AcFloor},
    {TEXT("kit.shop.papers"), 120.0, 50.0, 3.0, AcFloor},
    {TEXT("kit.shop.cupboard_steel"), 90.0, 45.0, 180.0, AcFloor},
    {TEXT("kit.shop.water_pot"), 50.0, 50.0, 85.0, AcFloor},
    {TEXT("kit.shop.stage_dais"), 700.0, 220.0, 40.0, AcFloor},
    {TEXT("kit.shop.curtain_stage"), 600.0, 15.0, 195.0, AcFloor},
    {TEXT("kit.shop.lectern"), 80.0, 40.0, 85.0, AcFloor},
    {TEXT("kit.shop.notice_board"), 180.0, 12.0, 90.0, AcWall},
    {TEXT("kit.shop.carrom_board_top"), 74.0, 74.0, 3.0, AcFloor},
    {TEXT("kit.shop.display_table"), 420.0, 80.0, 75.0, AcFloor},
    {TEXT("kit.shop.display_table_small"), 80.0, 50.0, 70.0, AcFloor},
    {TEXT("kit.shop.counter_shop"), 530.0, 60.0, 90.0, AcFloor},
    {TEXT("kit.shop.counter_shop_market"), 300.0, 80.0, 95.0, AcFloor},
    {TEXT("kit.shop.bed_frame"), 190.0, 90.0, 50.0, AcFloor},
    {TEXT("kit.shop.shelf_wall"), 150.0, 30.0, 180.0, AcFloor},
    {TEXT("kit.shop.rack_steel"), 650.0, 40.0, 180.0, AcFloor},
    {TEXT("kit.shop.rack_tools"), 650.0, 40.0, 180.0, AcFloor},
    {TEXT("kit.shop.table_weigh"), 100.0, 60.0, 85.0, AcFloor},
    {TEXT("kit.shop.bin_grain"), 80.0, 50.0, 70.0, AcFloor},
    {TEXT("kit.shop.sack_stack"), 60.0, 50.0, 70.0, AcFloor},
    {TEXT("kit.shop.carton_stack"), 60.0, 50.0, 70.0, AcFloor},
    {TEXT("kit.shop.bench_work"), 180.0, 70.0, 85.0, AcFloor},
    {TEXT("kit.shop.table_finishing"), 120.0, 60.0, 80.0, AcFloor},
    {TEXT("kit.shop.bolts_cloth"), 60.0, 50.0, 70.0, AcFloor},
    {TEXT("kit.shop.bin_offcut"), 50.0, 50.0, 60.0, AcFloor},
    {TEXT("kit.shop.desk_packing"), 160.0, 60.0, 78.0, AcFloor},
    {TEXT("kit.shop.trunk_wood"), 60.0, 40.0, 48.0, AcFloor},
    {TEXT("kit.shop.tea_counter"), 550.0, 60.0, 90.0, AcFloor},
    {TEXT("kit.shop.snack_case_glass"), 120.0, 33.0, 38.0, AcFloor},
    {TEXT("kit.shop.wall_bench"), 184.0, 40.0, 50.0, AcFloor},
    {TEXT("kit.shop.low_table"), 140.0, 60.0, 58.0, AcFloor},
    {TEXT("kit.shop.stove_platform"), 184.0, 80.0, 82.0, AcFloor},
    {TEXT("kit.shop.big_kettle"), 43.0, 23.0, 38.0, AcFloor},
    {TEXT("kit.shop.clay_cup_group"), 46.0, 30.0, 16.0, AcFloor},
    {TEXT("kit.shop.bread_and_biscuit_jars"), 60.0, 16.0, 22.0, AcFloor},
    {TEXT("kit.shop.basin_counter"), 144.0, 87.0, 88.0, AcFloor},
    {TEXT("kit.shop.rack_vessels"), 230.0, 38.0, 180.0, AcFloor},
    {TEXT("kit.shop.staff_desk"), 130.0, 60.0, 76.0, AcFloor},
    {TEXT("kit.shop.dining_table_long"), 220.0, 80.0, 76.0, AcFloor},
    {TEXT("kit.shop.bench_long"), 120.0, 28.0, 47.0, AcFloor},
    {TEXT("kit.shop.cubby_rack"), 130.0, 36.0, 160.0, AcFloor},
    {TEXT("kit.shop.trunk_child_a"), 50.0, 40.0, 50.0, AcFloor},
    {TEXT("kit.shop.trunk_child_b"), 50.0, 40.0, 50.0, AcFloor},
    {TEXT("kit.shop.bed_child_a"), 90.0, 190.0, 48.0, AcFloor},
    {TEXT("kit.shop.bed_child_b"), 90.0, 190.0, 48.0, AcFloor},
    {TEXT("kit.shop.bed_child_c"), 90.0, 190.0, 48.0, AcFloor},
    {TEXT("kit.shop.blackboard_small"), 130.0, 5.0, 80.0, AcWall},
    // School.
    {TEXT("kit.school.desk_double"), 100.0, 83.0, 76.0, AcFloor},
    {TEXT("kit.school.teacher_table"), 280.0, 70.0, 78.0, AcFloor},
    {TEXT("kit.school.teacher_chair"), 44.0, 45.0, 92.0, AcFloor},
    {TEXT("kit.school.blackboard"), 712.0, 12.0, 172.0, AcWall},
    {TEXT("kit.school.cupboard"), 70.0, 135.0, 180.0, AcFloor},
    {TEXT("kit.school.counter_high"), 280.0, 60.0, 96.0, AcFloor},
    {TEXT("kit.school.counter_low"), 290.0, 60.0, 76.0, AcFloor},
    {TEXT("kit.school.staff_desk"), 140.0, 70.0, 76.0, AcFloor},
    {TEXT("kit.school.waiting_bench"), 170.0, 42.0, 90.0, AcFloor},
    {TEXT("kit.school.notice_board_230"), 230.0, 4.0, 90.0, AcWall},
    {TEXT("kit.school.timetable_board"), 500.0, 17.0, 290.0, AcWall},
    {TEXT("kit.school.door_school"), 130.0, 4.0, 230.0, EPiecePivot::Hinge},
    {TEXT("kit.school.door_frame_school"), 150.0, 6.0, 238.0, AcWall},
    {TEXT("kit.school.window_school"), 200.0, 12.0, 130.0, AcWall},
    {TEXT("kit.school.gate_pillar"), 100.0, 60.0, 330.0, AcFloor},
    {TEXT("kit.school.pillar_verandah"), 40.0, 40.0, 330.0, AcFloor},
    {TEXT("kit.school.parapet_200"), 200.0, 25.0, 100.0, AcFloor},
    {TEXT("kit.school.gate_leaf"), 200.0, 4.0, 205.0, EPiecePivot::Hinge},
    {TEXT("kit.school.name_board"), 588.0, 8.0, 100.0, AcWall},
    {TEXT("kit.school.register_stand"), 64.0, 52.0, 107.0, AcFloor},
    {TEXT("kit.school.flag_post"), 200.0, 200.0, 740.0, AcFloor},
    {TEXT("kit.school.flag_plain"), 180.0, 4.0, 120.0, EPiecePivot::Line},
    {TEXT("kit.school.dais"), 800.0, 310.0, 30.0, AcFloor},
    {TEXT("kit.school.lectern"), 60.0, 40.0, 90.0, AcFloor},
    {TEXT("kit.school.goal_post"), 500.0, 120.0, 244.0, AcFloor},
    {TEXT("kit.school.tap_trough"), 200.0, 50.0, 40.0, AcFloor},
    {TEXT("kit.school.ceiling_fan_school"), 150.0, 150.0, 46.0, AcCeil},
    {TEXT("kit.school.bell_school"), 11.0, 11.0, 21.0, AcFloor},
    {TEXT("kit.school.book_pile"), 32.0, 23.0, 18.0, AcFloor},
    {TEXT("kit.school.chalk_box"), 18.0, 10.0, 5.0, AcFloor},
    // The virtual training hall.
    {TEXT("kit.hall.floor_panel_200"), 200.0, 200.0, 0.0, AcFloor},
    {TEXT("kit.hall.wall_panel_200x520"), 200.0, 9.0, 520.0, AcWall},
    {TEXT("kit.hall.ceiling_panel_200"), 200.0, 200.0, 12.0, AcCeil},
    {TEXT("kit.hall.barrier_post"), 6.0, 6.0, 90.0, AcFloor},
    {TEXT("kit.hall.barrier_rail_200"), 200.0, 4.0, 90.0, AcFloor},
    {TEXT("kit.hall.console"), 248.0, 68.0, 126.0, AcFloor},
    {TEXT("kit.hall.kiosk"), 156.0, 56.0, 122.0, AcFloor},
    {TEXT("kit.hall.pad_a"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_b"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_c"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_d"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_e"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_f"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_g"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.pad_h"), 42.0, 42.0, 6.0, AcFloor},
    {TEXT("kit.hall.platform_moving"), 240.0, 150.0, 12.0, AcFloor},
    {TEXT("kit.hall.wall_sliding"), 30.0, 240.0, 220.0, AcFloor},
    {TEXT("kit.hall.wall_corridor"), 600.0, 30.0, 220.0, AcFloor},
    {TEXT("kit.hall.barrier_swing"), 20.0, 140.0, 140.0, AcFloor},
    {TEXT("kit.hall.crates_stack"), 200.0, 80.0, 70.0, AcFloor},
    {TEXT("kit.hall.marker_beacon"), 24.0, 24.0, 140.0, AcFloor},
    {TEXT("kit.hall.desk_delivery"), 128.0, 88.0, 86.0, AcFloor},
};

/**
 * Pieces that are scanned models rather than kit models: which scan, and the size it is used at. Tree and plant scans come at one
 * size each, and a whole plant may honestly be younger, so this scale is not subject to MaxStretch.
 */
struct FAcScan
{
    const TCHAR* Id;
    const TCHAR* Scan;
    double Scale;
};
constexpr FAcScan AcScans[] = {
    {TEXT("kit.tree.street_a"), TEXT("scan.tree_small_02"), 1.2},   // 4.6 m scan, a 5.5 m street tree
    {TEXT("kit.tree.street_b"), TEXT("scan.island_tree_02"), 1.35}, // 3.4 m scan, 4.6 m with a wide crown
    {TEXT("kit.plant.pot_a"), TEXT("scan.potted_plant_01"), 0.74},  // 59 x 63 x 134 scan, 44 wide and 99 high
    {TEXT("kit.plant.pot_b"), TEXT("scan.potted_plant_01"), 0.57},  // the same plant younger, for balconies
};

const FAcScan* AcFindScan(const TCHAR* Id)
{
    for (const FAcScan& Scan : AcScans)
    {
        if (FCString::Strcmp(Scan.Id, Id) == 0)
        {
            return &Scan;
        }
    }
    return nullptr;
}

FTransform AcTransform(const FPieceSpec& Spec, const FVector& Pivot, const FVector& Front, const FVector& Scale)
{
    const FAcScan* Scan = AcFindScan(Spec.Id);
    return FTransform(Spec.Pivot == EPiecePivot::Vehicle ? HeadingRotation(Front) : FacingRotation(Front), Pivot,
                      Scan != nullptr ? Scale * Scan->Scale : Scale);
}
} // namespace

TConstArrayView<FPieceSpec> AllPieces()
{
    return TConstArrayView<FPieceSpec>(AcPieces, UE_ARRAY_COUNT(AcPieces));
}

const FPieceSpec* FindPieceSpec(const TCHAR* Id)
{
    if (Id == nullptr)
    {
        return nullptr;
    }
    for (const FPieceSpec& Spec : AcPieces)
    {
        if (FCString::Strcmp(Spec.Id, Id) == 0)
        {
            return &Spec;
        }
    }
    return nullptr;
}

FString PieceAssetPath(const FString& Id)
{
    const FAcScan* Scan = AcFindScan(*Id);
    FString Name = Scan != nullptr ? FString(Scan->Scan) : Id;
    Name.RemoveFromStart(TEXT("kit."));
    Name.ReplaceInline(TEXT("."), TEXT("_"));
    return FString(TEXT("/Game/PW/Kit/SM_")) + Name;
}

bool FitPiece(const FVector& Wanted, const FVector& Nominal, FVector& OutScale)
{
    constexpr double Hair = 1.0e-6;
    OutScale = FVector::OneVector;
    for (int32 Axis = 0; Axis < 3; ++Axis)
    {
        if (Wanted[Axis] <= Hair || Nominal[Axis] <= Hair)
        {
            continue; // not constrained: as modelled
        }
        const double Scale = Wanted[Axis] / Nominal[Axis];
        if (FMath::Abs(Scale - 1.0) > MaxStretch + Hair)
        {
            OutScale = FVector::OneVector;
            return false;
        }
        OutScale[Axis] = Scale;
    }
    return true;
}

FQuat FacingRotation(const FVector& Front)
{
    // Yaw turns +Y into (-sin, cos). Mesh +X then points to (Front.Y, -Front.X): the right hand of someone looking at the front.
    return FQuat(FVector::UpVector, FMath::Atan2(-Front.X, Front.Y));
}

FQuat HeadingRotation(const FVector& Heading)
{
    return FQuat(FVector::UpVector, FMath::Atan2(Heading.Y, Heading.X));
}

FPiece PlacePiece(const TCHAR* Id, const FBox& Envelope, const FVector& Front, const FLinearColor& Tint)
{
    FPiece Out;
    const FPieceSpec* Spec = FindPieceSpec(Id);
    if (Spec == nullptr || Spec->Pivot == EPiecePivot::Line)
    {
        return Out;
    }
    const bool bVehicle = Spec->Pivot == EPiecePivot::Vehicle;
    const FVector Size = Envelope.GetSize();
    // The envelope is axis aligned and so is Front, so one world axis is the piece's depth (its length for a vehicle) and the other its width.
    const bool bFrontAlongX = FMath::Abs(Front.X) > FMath::Abs(Front.Y);
    const double Along = bFrontAlongX ? Size.X : Size.Y;
    const double Across = bFrontAlongX ? Size.Y : Size.X;
    const FVector Wanted(bVehicle ? Along : Across, bVehicle ? Across : Along, Size.Z);
    FVector Scale;
    if (!FitPiece(Wanted, FVector(Spec->Width, Spec->Depth, Spec->Height), Scale))
    {
        return Out;
    }
    FVector Pivot = Envelope.GetCenter();
    const bool bTop = Spec->Pivot == EPiecePivot::WallTop || Spec->Pivot == EPiecePivot::Ceiling;
    Pivot.Z = bTop ? Envelope.Max.Z : Envelope.Min.Z;
    if (Spec->Pivot == EPiecePivot::Wall || Spec->Pivot == EPiecePivot::WallTop)
    {
        Pivot -= Front * (0.5 * Along);
    }
    else if (Spec->Pivot == EPiecePivot::Hinge)
    {
        Pivot -= FVector(Front.Y, -Front.X, 0.0) * (0.5 * Across);
    }
    Out.Id = FName(Id);
    Out.At = AcTransform(*Spec, Pivot, Front, Scale);
    Out.Tint = Tint;
    return Out;
}

FPiece PlacePieceAt(const TCHAR* Id, const FVector& Pivot, const FVector& Front, const FLinearColor& Tint)
{
    FPiece Out;
    if (const FPieceSpec* Spec = FindPieceSpec(Id))
    {
        Out.Id = FName(Id);
        Out.At = AcTransform(*Spec, Pivot, Front, FVector::OneVector);
        Out.Tint = Tint;
    }
    return Out;
}

TArray<FPiece> TilePiece(const TCHAR* Id, const FBox& Envelope, const FVector& Front, const FLinearColor& Tint)
{
    TArray<FPiece> Out;
    const FPieceSpec* Spec = FindPieceSpec(Id);
    if (Spec == nullptr || Spec->Width <= 0.0)
    {
        return Out;
    }
    const bool bFrontAlongX = FMath::Abs(Front.X) > FMath::Abs(Front.Y);
    const FVector Size = Envelope.GetSize();
    const double Across = bFrontAlongX ? Size.Y : Size.X;
    const int32 Count = FMath::Max(1, FMath::RoundToInt32(Across / Spec->Width));
    const FVector Step = (bFrontAlongX ? FVector(0.0, 1.0, 0.0) : FVector(1.0, 0.0, 0.0)) * (Across / Count);
    for (int32 I = 0; I < Count; ++I)
    {
        FBox Cell = Envelope;
        Cell.Min += Step * static_cast<double>(I);
        Cell.Max = Cell.Min + Step + (bFrontAlongX ? FVector(Size.X, 0.0, Size.Z) : FVector(0.0, Size.Y, Size.Z));
        const FPiece Piece = PlacePiece(Id, Cell, Front, Tint);
        if (!Piece.IsSet())
        {
            Out.Reset();
            return Out;
        }
        Out.Add(Piece);
    }
    return Out;
}

TArray<FPiece> TileBest(TConstArrayView<const TCHAR*> Ids, const FBox& Envelope, const FVector& Front)
{
    TArray<FPiece> Best;
    double BestStretch = TNumericLimits<double>::Max();
    for (const TCHAR* Id : Ids)
    {
        TArray<FPiece> Run = TilePiece(Id, Envelope, Front);
        const double Stretch = Run.IsEmpty() ? BestStretch : FMath::Abs(Run[0].At.GetScale3D().X - 1.0);
        if (Stretch < BestStretch)
        {
            BestStretch = Stretch;
            Best = MoveTemp(Run);
        }
    }
    return Best;
}

FPiece PlaceTree(const FVector& Foot, uint32 Hash)
{
    static const TCHAR* const Trees[] = {TEXT("kit.tree.street_a"), TEXT("kit.tree.street_b")};
    const double Turn = UE_DOUBLE_TWO_PI * static_cast<double>((Hash >> 8) & 0xFFu) / 256.0;
    FPiece Tree = PlacePieceAt(PickVariant(Hash, Trees), Foot, FVector(FMath::Cos(Turn), FMath::Sin(Turn), 0.0));
    const double Size = 0.9 + 0.2 * static_cast<double>((Hash >> 16) & 0xFFu) / 255.0;
    Tree.At.SetScale3D(Tree.At.GetScale3D() * Size);
    return Tree;
}

TArray<FPiece> PlaceSpan(const TCHAR* Id, const FVector& From, const FVector& To, double Sag)
{
    TArray<FPiece> Out;
    const FPieceSpec* Spec = FindPieceSpec(Id);
    const FVector Delta = To - From;
    if (Spec == nullptr || Spec->Pivot != EPiecePivot::Line || FVector2D(Delta.X, Delta.Y).Size() < 1.0)
    {
        return Out;
    }
    const int32 Count = FMath::Max(1, FMath::RoundToInt32(Delta.Size() / Spec->Width));
    const auto Cord = [&](double T) { return From + Delta * T - FVector(0.0, 0.0, 4.0 * Sag * T * (1.0 - T)); };
    for (int32 I = 0; I < Count; ++I)
    {
        const FVector A = Cord(static_cast<double>(I) / Count);
        const FVector Run = Cord(static_cast<double>(I + 1) / Count) - A;
        FVector Scale;
        if (!FitPiece(FVector(Run.Size(), 0.0, 0.0), FVector(Spec->Width, Spec->Depth, Spec->Height), Scale))
        {
            Out.Reset();
            return Out;
        }
        FPiece Piece;
        Piece.Id = FName(Id);
        // Yaw and pitch only: the flags keep hanging straight down.
        Piece.At = FTransform(Run.Rotation(), A, Scale);
        Out.Add(Piece);
    }
    return Out;
}
} // namespace PWArt
