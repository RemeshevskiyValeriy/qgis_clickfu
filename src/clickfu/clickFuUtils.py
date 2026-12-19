# ******************************************************************************
#
# Click-fu
# ---------------------------------------------------------
# Send click coordinates to various geoservices.
#
# Copyright (C) 2008-2010 Barry Rownligson (barry.rowlingson@gmail.com)
#               2014 NextGIS (info@nextgis.org)
#
# This source is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free
# Software Foundation, either version 2 of the License, or (at your option)
# any later version.
#
# This code is distributed in the hope that it will be useful, but WITHOUT ANY
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
# FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
# details.
#
# A copy of the GNU General Public License is available on the World Wide Web
# at <http://www.gnu.org/licenses/>. You can also obtain it by writing
# to the Free Software Foundation, 51 Franklin Street, Suite 500 Boston,
# MA 02110-1335 USA.
#
# ******************************************************************************

from qgis.core import QgsCoordinateReferenceSystem, QgsCoordinateTransform
from qgis.gui import QgsMapTool
from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import QAction


class cfAction(QAction):
    def __init__(self, iface):
        super().__init__(self.name(), iface.mainWindow())
        self.canvas = iface.mapCanvas()
        self.tool = cfTool(self.canvas, self.createURL)
        self.tool.setParent(self)
        self.setWhatsThis(self.desc())
        self.setToolTip(self.desc())
        self.triggered.connect(self.doit)

    def doit(self):
        self.canvas.setMapTool(self.tool)


class cfTool(QgsMapTool):
    def __init__(self, canvas, urlCreator):
        super().__init__(canvas)
        self.canvas = canvas
        self.urlCreator = urlCreator

    def canvasReleaseEvent(self, e):
        settings = self.canvas.mapSettings()
        transform = QgsCoordinateTransform(
            settings.destinationCrs(),
            QgsCoordinateReferenceSystem.fromEpsgId(4326),
            settings.transformContext(),
        )
        point = transform.transform(e.originalMapPoint())
        url = self.urlCreator(point.y(), point.x())
        QDesktopServices.openUrl(QUrl(url))


def convertLat(lat):
    """convert latitude in signed decimal degrees to (degrees, minutes, seconds, hemisphere)"""
    return convertDMS(lat, "NS")


def convertLon(lon):
    return convertDMS(lon, "EW")


def convertDMS(dms, hemis):
    if dms > 0:
        hemi = hemis[0]
    else:
        hemi = hemis[1]
        dms = -dms
    d = int(dms)
    ms = (dms - d) * 60.0
    m = int(ms)
    s = (ms - m) * 60.0
    return (d, m, s, hemi)
