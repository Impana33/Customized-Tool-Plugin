import os
from qgis.core import *
from qgis.utils import iface
from qgis.PyQt import uic
from qgis.PyQt import QtWidgets
from qgis.core import (
    QgsApplication,
    QgsProject,
    QgsVectorLayer,
    QgsFeature,
    QgsGeometry,
    QgsPointXY,
    QgsRectangle,
    QgsVectorFileWriter,
    QgsCoordinateReferenceSystem
)
from .LinestringTiling import *
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(os.path.realpath(__file__)), "LinestringTiling.ui"))
# FORM_CLASS, _ = uic.loadUiType("C:\Users\Administrator.PHOTO41\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\secon_tools\Tools\DxfImport.ui")


class LinestringTilingDailog(QtWidgets.QDialog, FORM_CLASS):
    def on_process_clicked(self):
        self.iface.messageBar().clearWidgets()
        if self.Input_Layer.currentLayer()!= None:
            

            output_path_dir = self.OutputDirectoryWidget.filePath()

            width = self.TileWidthSpinBox.value()
            height = self. TileHeightSpinBox.value()

            Process_to_Tiling(self.iface, self.Input_Layer.currentLayer(), output_path_dir, width, height)
        else:
            self.iface.messageBar().pushMessage("Input layer list not found", Qgis.MessageLevel.Critical)


    def __init__(self, iface,parent=None):
        """Constructor."""
        self.iface =iface
        super(LinestringTilingDailog, self).__init__(parent)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.ProcessBut.clicked.connect(self.on_process_clicked)