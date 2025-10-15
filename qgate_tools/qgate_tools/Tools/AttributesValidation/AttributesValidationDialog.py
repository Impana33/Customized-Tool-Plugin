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
from .AttributesValidation import *
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(os.path.realpath(__file__)), "AttributesValidation.ui"))
# FORM_CLASS, _ = uic.loadUiType("C:\Users\Administrator.PHOTO41\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\secon_tools\Tools\DxfImport.ui")


class AttributesValidationDialog(QtWidgets.QDialog, FORM_CLASS):
    def on_process_clicked(self):
        self.iface.messageBar().clearWidgets()
        layer1 = self.InputLayerCB.currentLayer()
        layer2 = self.ReferenceLayerCB.currentLayer()

        # Check if the layers are valid
        if layer1 ==None:
            self.iface.messageBar().pushMessage("Error", "input layer is not valid.", level=Qgis.Critical)
            return
        if layer2 ==None:
            self.iface.messageBar().pushMessage("Error", "reference layer is not valid.", level=Qgis.Critical)
            return

        compare_layers(self.iface,layer1, layer2, self.IDColumnTxt.text(),self.ColumnsInput.text())
        
        


    def __init__(self, iface,parent=None):
        """Constructor."""
        self.iface =iface
        super(AttributesValidationDialog, self).__init__(parent)
        # Set up the user interface from Designer.
        # After setupUI you can access any designer object by doing
        # self.<objectname>, and you can use autoconnect slots - see
        # http://qt-project.org/doc/qt-4.8/designer-using-a-ui-file.html
        # #widgets-and-dialogs-with-auto-connect
        self.setupUi(self)
        self.ProcessBut.clicked.connect(self.on_process_clicked)