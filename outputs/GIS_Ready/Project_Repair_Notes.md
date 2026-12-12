# ArcGIS Pro startup issue and saved-file verification

ArcGIS Pro opened the empty map inherited from the template. The original APRX and the ArcGIS Pro 3.x APRX extracted from the original PPKX both stored `CIMPATH=map/map.json` as their opening view. The active desktop window independently showed that empty **Map** tab. The saved files contained the six populated research maps and the A2 layout.

The empty template map was removed from the project copy. The repaired saved startup record points to **02 | Best track and peak sectors**, centred at 134.5°E, 14.5°N. ArcGIS Pro rendered that map, including the track and wind sectors, during the repair. I reopened the repaired APRX from disk through ArcPy and extracted the rebuilt PPKX into a fresh directory. I checked the startup record inside its ArcGIS Pro 3.x APRX and reopened that APRX with ArcPy. Both saved copies had six populated maps, the layout with four map frames, and zero broken layer sources.

Use `outputs/Anatomy_of_the_Storm_GIS.aprx` beside this `GIS_Ready` folder, or open `outputs/Anatomy_of_the_Storm_repaired.ppkx` in ArcGIS Pro for a portable package. The original root APRX is open and Windows prevented replacing it in place. A repaired sibling exists in the project root as `Anatomy of the Storm.repaired.aprx` and references the original `Processed_Data/Haiyan.gdb`. The repaired APRX in `outputs` references the verified copy in `GIS_Ready/01_Vectors`.

The poster design and analytical datasets and tables were preserved. See [ArcGIS verification](ArcGIS_Project_Audit.json), [geodatabase feature inventory](Feature_Class_Inventory.csv), [geodatabase raster inventory](Geodatabase_Raster_Inventory.csv) and [standalone raster inventory](Raster_Inventory.csv).

