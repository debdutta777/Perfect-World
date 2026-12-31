cd /d/PWWork/home; O=D:/PWWork/artlab
k=kit.homeroom.
bash bl.sh hrB --modules kit_homeroom --out D:/PWWork/home/junk --textures $O/tex --sheet $O/sheets/hr_1.png --samples 32 --only ${k}bed_kantha,${k}almirah_blue,${k}shelf_books,${k}window_set,${k}curtain_side,${k}mat_reed,${k}door_leaf,${k}door_frame
bash bl.sh hrC --modules kit_homeroom --out D:/PWWork/home/junk --textures $O/tex --sheet $O/sheets/hr_2.png --samples 32 --only ${k}hanging_planter,${k}desk_set,${k}gamcha_chair,${k}wall_lamp,${k}hooks_tote,${k}picture_flower,${k}picture_dome,${k}picture_river,${k}picture_child,${k}nightstand,${k}basket_stool,${k}plant_pot
echo done > hr.done
