from PyQt5.QtWidgets import QFileDialog
import os
import csv
import math
from qgis.core import QgsRasterLayer, QgsUnitTypes, Qgis
import numpy as np
from osgeo import gdal

def process_and_save_raster_info(iface, input_layer_paths, output_layer_path):
    if not input_layer_paths:   
        print("No input files provided.")
        return

    if not output_layer_path:
        print("No output file path provided.")
        return

    # Open CSV file for writing
    with open(output_layer_path, mode='w', newline='') as csvfile:
        csvwriter = csv.writer(csvfile)
        csvwriter.writerow(["File Name", "Single Pixel Area (sq km)", "Total Pixel Count", "Total Area (sq km)", "Resolution Unit"])

        for file_path in input_layer_paths:
            if file_path:
                if not (file_path.lower().endswith('.tif') or file_path.lower().endswith('.tiff')):
                    print(f"Skipping {file_path}: Not a valid TIFF file.")
                    iface.messageBar().pushMessage("Warning", f"{file_path} is not a valid TIFF file.", level=Qgis.Warning)
                    continue

                raster_layer = QgsRasterLayer(file_path, os.path.basename(file_path))
                raster_path = raster_layer.source()
                dataset = gdal.Open(raster_path)

                if not raster_layer.isValid():
                    error_message = raster_path.loadError()  # Get specific loading error
                    print(f"Layer {file_path} failed to load! Error: {error_message}")
                    iface.messageBar().pushMessage("Error", f"Layer {file_path} failed to load: {error_message}", level=Qgis.Warning)
                    continue

                total_valid_pixel_count = 0

                for band_index in range(1, dataset.RasterCount + 1):
                    band = dataset.GetRasterBand(band_index)
                    no_dataValue = band.GetNoDataValue()
                    print(f"Band {band_index} No Data Value: {no_dataValue}")

                    data = band.ReadAsArray()
                    if no_dataValue is not None:
                        valid_pixels = np.sum(data != no_dataValue)
                    else:
                        valid_pixels = data.size

                    total_valid_pixel_count += valid_pixels

                width = dataset.RasterXSize
                height = dataset.RasterYSize
                pixel_size_x = dataset.GetGeoTransform()[1]
                pixel_size_y = abs(dataset.GetGeoTransform()[5])
                pixel_area_sqm = pixel_size_x * pixel_size_y

                # Get CRS unit
                crs_unit = raster_layer.crs().mapUnits()
                
                # Determine pixel area in sq km based on CRS unit
                if crs_unit == QgsUnitTypes.DistanceMeters:
                    pixel_area_sqkm = pixel_area_sqm / 1_000_000
                    resolution_unit = "Meters"
                elif crs_unit == QgsUnitTypes.DistanceCentimeters:
                    pixel_area_sqkm = pixel_area_sqm / 10_000_000
                    resolution_unit = "Centimeters"
                elif crs_unit == QgsUnitTypes.DistanceFeet:
                    pixel_area_sqkm = pixel_area_sqm * 0.092903 / 1_000_000
                    resolution_unit = "Feet"
                elif crs_unit == QgsUnitTypes.DistanceMiles:
                    pixel_area_sqkm = pixel_area_sqm * 0.00064516 / 1_000_000
                    resolution_unit = "Miles"
                elif crs_unit == QgsUnitTypes.DistanceDegrees:
                    avg_earth_radius = 6371000  # in meters
                    pixel_area_sqm = (avg_earth_radius ** 2) * pixel_size_x * pixel_size_y * (math.pi / 180) ** 2
                    pixel_area_sqkm = pixel_area_sqm / 1_000_000
                    resolution_unit = "Degrees"
                else:
                    print(f"Unsupported CRS unit for layer {file_path}. Skipping.")
                    continue

                total_area_sqkm = total_valid_pixel_count * pixel_area_sqkm

                print(f"Layer: {file_path}")
                print(f"Area of one pixel: {pixel_area_sqkm:.6f} square kilometers")
                print(f"Total pixel count: {total_valid_pixel_count}")
                print(f"Total area of the raster: {total_area_sqkm:.6f} square kilometers")

                # Write results to CSV
                csvwriter.writerow([os.path.basename(file_path), pixel_area_sqkm, total_valid_pixel_count, total_area_sqkm, resolution_unit])

                # Close the dataset after processing
                dataset = None
                
    print(f"Results saved to {output_layer_path}")
