import os
from qgis.core import Qgis
from qgis.core import (
    QgsApplication,
    QgsProject,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsRectangle,
    QgsVectorFileWriter,
    QgsCoordinateReferenceSystem,
    Qgis  # Added this line
)
from qgis.utils import iface
from qgis.PyQt import uic
from qgis.PyQt import QtWidgets
from qgis.gui import QgsFileWidget
import csv
import math
from qgis.core import QgsRasterLayer, QgsUnitTypes
from .RasterAreaCalculator import *
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(os.
path.realpath(__file__)), "RasterAreaCalculator.ui"))
import re
# FORM_CLASS, _ = uic.loadUiType("C:\Users\Administrator.PHOTO41\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\secon_tools\Tools\DxfImport.ui")


class RasterAreaCalculatorDialog(QtWidgets.QDialog, FORM_CLASS):

    def on_process_clicked(self):
        self.iface.messageBar().clearWidgets()
        print("The Raster Area Tool is created successfully")

        # Get the file paths from the input and output widgets
        input_layer_path = self.Input_Layer.filePath()  # Assuming the UI has an Input_Layer widget
        output_layer_path = self.Output_Layer.filePath()

        if not input_layer_path:
            self.iface.messageBar().pushMessage("Error", "No input layers selected.", level=Qgis.Critical)
            return

        if not output_layer_path:
            self.iface.messageBar().pushMessage("Error", "No output file selected.", level=Qgis.Critical)
            return

        # Define the splitFilePaths function
        def splitFilePaths(file_path: str) -> list:
            if not file_path.strip():  # Fix the variable name here
                return []
            # Use regex to split the string while preserving quoted file paths
            return re.findall(r'\"(.*?)\"|\S+', file_path)

        # Call the processing function with iface
        input_layer_paths = splitFilePaths(input_layer_path)

        process_and_save_raster_info(self.iface, input_layer_paths, output_layer_path)

        self.accept()


        
    def __init__(self, iface, parent=None):
        """Constructor."""
        self.iface = iface
        super(RasterAreaCalculatorDialog, self).__init__(parent)
        
        # Set up the user interface from Designer
        self.setupUi(self)

        # Connect the process button to the on_process_clicked function
        

        # Set up the output layer widget for saving a CSV
        self.Input_Layer.setStorageMode(QgsFileWidget.GetMultipleFiles)
        
        self.Output_Layer.setStorageMode(QgsFileWidget.SaveFile)
        self.Output_Layer.setFilter("CSV files (*.csv)")
        self.ProcessBut.clicked.connect(self.on_process_clicked)
