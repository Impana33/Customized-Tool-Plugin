import os
import csv
from qgis.core import *
from qgis.core import (
    QgsProject,
    QgsFeature,
    QgsGeometry,
    QgsRectangle,
    QgsVectorLayer,
    QgsField,
    QgsFields,
    QgsVectorFileWriter,
    QgsSpatialIndex,
    QgsFeatureRequest,
    QgsWkbTypes,
    QgsCoordinateReferenceSystem
)
from qgis.PyQt.QtCore import QVariant


def check_tile_dimension(dimension):
    try:
        dimension = float(dimension)
        if dimension <=0:
            raise ValueError("dimension must be grater than zero")
    except ValueError as e:
        raise ValueError("Invalid dimension format please enter a valid numeric Value")
        
    return dimension    
        
    
def Validate_output_directory(directory_path):
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    if not os.path.isdir(output_dir):
        raise ValueError("The specified path is not a valid directory")
    if not os.access(directory_path, os.W_OK):
        raise ValueError("The directory is not writable. please give permission")
    return directory_path

def create_tile_polygon(layer, tile_width, tile_height):
    extent = layer.extent()

    xmin, xmax = extent.xMinimum(), extent.xMaximum()
    ymin, ymax = extent.xMinimum(), extent.yMaximum()

    print(f"Layer extent: xmin={xmin}, xmax={xmax}, ymin={ymin}, ymax= {ymax}")


    tiles = []
    tile_id = 0

    for x in range(int(xmin), int(xmax), int(tile_width)):
        for y in range(int(ymin), int(ymax), int(tile_height)):
            rect = QgsRectangle(x, y, x+tile_width, y+tile_height)
            tile_geom = QgsGeometry.fromRect(rect)

            # Create feature with geometry and set attributes
            tile_feature = QgsFeature()
            tile_feature.setGeometry(tile_geom)
            tile_filename= f"tile_{tile_id}.shp"
            tile_feature.setAttributes([tile_id, tile_filename])


            tiles.append((tile_feature, []))
            print(f"Tile ID:{tilr_id}, Filename: {tile_filename}")

            tile_id += 1
    return tiles

def save_linestring_to_files(tiles, layer, output_dir):
    report = []
    total_output_linestrings = 0
    for tilefeature, line_feature in tiles:

        if len(line_features)>0:
            fields = layer.fileds()
            tile_attributes = tile_feature.attributes()
            tile_filename = tile_attributes[1]
            output_path = os.path.join(output_dir, tile_filename)

            try:

                writer = QgsVectorFileWriter(
                    output_path, "UTF-8", fields, QgsWkbTypes.LineString, layer.crs(), "ESRI Shapefile"   
                )

                for feature in line_feature:
                    writer.addFeature(feature)
                    total_output_linestrings +=1

                del writer
                print(f"Saved {len(line_feature)} lines for tile {tile_attributes[0]} to {output_path}")

                report.append([tile_attributes[0], tile_filename, len(line_feature)])
            except Exception as e:
                print(f" Error saving tile {tile_attributes[0]}: {str(e)}")
    return report, total_output_linestrings

def Save_csv_report(report, output_dir):
    csv_path = os.path.join(output_dir, "LinestingTile_Report.csv")

    with open(csv_path, 'w', newline ='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Tile ID", "Filename", "LineString Count"])
        writer.writerows(report)

    print(f"CSV report saved to {csv_path}")

def Process_to_Tiling(iface, layer, output_dir, width, height):
    if not layer or layer.wkbType() != QgsWkbTypes.LineString:
        print("Please select a linestring layer")
    else:
        try:
            tile_width = validate_tile_size(width)
            tile_height = validate_tile_size(height)
            output_dir = Validate_output_directory(output_dir)

            # Create tile polygons
            tiles = create_tile_polygon(layer, tile_width, tile_height)

            # Assign Linestring to tiles
            tiles_with_linestring = assign_lines_to_tiles(tiles, layer)

            # Create tile layer with non-empty tiles
            tile_layer = create_tile_layer(tiles_with_linestring, layer.crs(), output_dir)

            # Save linestring within each tile to separate files and get total output linestring
            report, total_output_linestrings = save_linestring_to_files(tiles_with_linestring, layer,output_dir)

            # Save CSV report
            save_csv_report(report, output_dir)
            # Print total output lines
            iface.messageBar().pushMessage(f"Total output lines: {total_output_linestrings}", Qgis.MessageLevel.Success)
        except ValueError as ve:
            iface.messageBar().pushMessage(f"Input validation error: {str(ve)}", Qgis.MessageLevel.Critical)
        except Exception as e:
            iface.messageBar().pushMessage(f"An error occurred: {str(e)}", Qgis.MessageLevel.Critical)








        



