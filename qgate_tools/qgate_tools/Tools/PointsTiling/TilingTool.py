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

def validate_tile_size(tile_size):
    try:
        tile_size = float(tile_size)
        if tile_size <= 0:
            raise ValueError("Tile size must be a positive number.")
    except ValueError:
        raise ValueError("Invalid tile size format. Please enter a numeric value.")
    return tile_size

def validate_output_path(output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    if not os.path.isdir(output_dir):
        raise ValueError("Invalid output directory path.")
    if not os.access(output_dir, os.W_OK):
        raise ValueError("Output directory is not writable.")
    return output_dir

def create_tile_polygons(layer, tile_width, tile_height):
    extent = layer.extent()
    xmin, xmax = extent.xMinimum(), extent.xMaximum()
    ymin, ymax = extent.yMinimum(), extent.yMaximum()
    
    print(f"Layer extent: xmin={xmin}, xmax={xmax}, ymin={ymin}, ymax={ymax}")

    tiles = []
    
    x = xmin
    tile_id = 0
    while x < xmax:
        y = ymin
        while y < ymax:
            rect = QgsRectangle(x, y, x + tile_width, y + tile_height)
            tile_geom = QgsGeometry.fromRect(rect)
            tile_feature = QgsFeature()
            tile_feature.setGeometry(tile_geom)
            tile_filename = f"tile_{tile_id}.shp"
            tile_feature.setAttributes([tile_id, tile_filename])
            
            tiles.append((tile_feature, []))  # Initialize tile with an empty list for points
            print(f"Tile ID: {tile_id}, Filename: {tile_filename}")
            tile_id += 1
            
            y += tile_height
        x += tile_width
    
    return tiles

def assign_points_to_tiles(tiles, layer):
    index = QgsSpatialIndex(layer.getFeatures())
    
    for point_feature in layer.getFeatures():
        point_geom = point_feature.geometry()
        
        # Find the tile that contains the point or has the point on its boundary
        assigned_to_tile = False
        for tile_id, (tile_feature, point_features) in enumerate(tiles):
            tile_geom = tile_feature.geometry()
            if tile_geom.contains(point_geom) or tile_geom.touches(point_geom):
                point_features.append(point_feature)
                assigned_to_tile = True
                break
        
        if not assigned_to_tile:
            print(f"Warning: Point {point_feature.id()} is not assigned to any tile.")
    
    return tiles

def create_tile_layer(tiles, crs,output_dir):
    output_file =os.path.join(output_dir, "tiles.shp")
    fields = QgsFields()
    fields.append(QgsField("id", QVariant.Int))
    fields.append(QgsField("filename", QVariant.String))
    
    tile_layer = QgsVectorLayer("Polygon?crs=" + crs.authid(), "Tile Layer", "memory")
    provider = tile_layer.dataProvider()
    provider.addAttributes(fields)
    tile_layer.updateFields()
    
    for tile_feature, _ in tiles:
        # Only add tiles that have points assigned
        if len(_):
            provider.addFeature(tile_feature)
    QgsVectorFileWriter.writeAsVectorFormat(tile_layer, output_file, "UTF-8", crs, "ESRI Shapefile")
    QgsProject.instance().addMapLayer(tile_layer)
    return tile_layer

def save_points_to_files(tiles, layer, output_dir):
    report = []
    total_output_points = 0
    
    for tile_feature, point_features in tiles:
        # Only save tiles that have points assigned
        if len(point_features) > 0:
            fields = layer.fields()
            tile_attributes = tile_feature.attributes()
            tile_filename = tile_attributes[1]  # Assuming 'filename' is the second attribute
            output_path = os.path.join(output_dir, tile_filename)
            
            try:
                writer = QgsVectorFileWriter(
                    output_path, "UTF-8", fields, QgsWkbTypes.Point, layer.crs(), "ESRI Shapefile"
                )
                for feature in point_features:
                    writer.addFeature(feature)
                    total_output_points += 1
                del writer
                print(f"Saved {len(point_features)} points for tile {tile_attributes[0]} to {output_path}")
                
                # Append information to report
                report.append([tile_attributes[0], tile_filename, len(point_features)])
            
            except Exception as e:
                print(f"Error saving tile {tile_attributes[0]}: {str(e)}")
    
    return report, total_output_points

def save_csv_report(report, output_dir):
    csv_path = os.path.join(output_dir, "tiles_report.csv")
    
    with open(csv_path, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Tile ID", "Filename", "Point Count"])
        writer.writerows(report)
    
    print(f"CSV report saved to {csv_path}")


def Process_to_Tiling(iface,layer,output_dir,width,height):
    # Main script execution
    #layer = iface.activeLayer()

    # Check if the active layer is a point layer
    if not layer or layer.wkbType() != QgsWkbTypes.Point:
        print("Please select a point layer.")
    else:
        try:
            # Get user inputs
            tile_width = validate_tile_size(width)  # Example default tile width
            tile_height = validate_tile_size(height)  # Example default tile height
            output_dir = validate_output_path(output_dir)  # Replace with desired output directory
            
            # Create tile polygons
            tiles = create_tile_polygons(layer, tile_width, tile_height)
            
            # Assign points to tiles
            tiles_with_points = assign_points_to_tiles(tiles, layer)
            
            # Create tile layer with non-empty tiles
            tile_layer = create_tile_layer(tiles_with_points, layer.crs(),output_dir)
            
            # Save points within each tile to separate files and get total output points
            report, total_output_points = save_points_to_files(tiles_with_points, layer, output_dir)
            
            # Save CSV report
            save_csv_report(report, output_dir)
            
            # Print total output points
            #print(f"Total output points: {total_output_points}")
            iface.messageBar().pushMessage(f"Total output points: {total_output_points}", Qgis.MessageLevel.Success)
        except ValueError as ve:
            iface.messageBar().pushMessage(f"Input validation error: {str(ve)}", Qgis.MessageLevel.Critical)
            #print(f"Input validation error: {str(ve)}")
        except Exception as e:
            iface.messageBar().pushMessage(f"An error occurred: {str(e)}", Qgis.MessageLevel.Critical)
            #print(f"An error occurred: {str(e)}")
