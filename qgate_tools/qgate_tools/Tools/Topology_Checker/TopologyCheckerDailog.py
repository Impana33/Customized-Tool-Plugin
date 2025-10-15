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
from .Topology_Checker import *
FORM_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(os.path.realpath(__file__)), "Topology_Checker.ui"))
FORM_PANEL_CLASS, _ = uic.loadUiType(os.path.join(os.path.dirname(os.path.realpath(__file__)), "Topology_Checker_pannel.ui"))


# FORM_CLASS, _ = uic.loadUiType("C:\Users\Administrator.PHOTO41\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins\secon_tools\Tools\DxfImport.ui")


class TopologyCheckerDailog(QtWidgets.QDialog, FORM_CLASS):  
    def __init__(self, iface, parent=None):
        """Constructor."""
        self.iface = iface
        super(TopologyCheckerDailog, self).__init__(parent)
        self.setupUi(self)

        # Connect the button to the method to open the second widget
        self.opening_new_widget.clicked.connect(self.open_topology_checker_panel)

    def on_process_clicked(self):
        self.iface.messageBar().clearWidgets()

    def open_topology_checker_panel(self):
        """Open the Topology Checker Panel dialog."""
        self.panel_dialog = TopologyCheckerPanelDialog(self.iface)
        self.panel_dialog.exec_()

class TopologyCheckerPanelDialog(QtWidgets.QDialog, FORM_PANEL_CLASS):
    def __init__(self, iface, parent=None):
        """Constructor for the topology checker panel dialog."""
        self.iface = iface
        super(TopologyCheckerPanelDialog, self).__init__(parent)
        self.setupUi(self)

        

        

        