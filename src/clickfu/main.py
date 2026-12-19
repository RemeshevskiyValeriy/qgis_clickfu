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

from pathlib import Path

from qgis.core import QgsApplication
from qgis.PyQt.QtCore import QCoreApplication, QLocale, QTranslator
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from clickfu.about_dialog import AboutDialog
from clickfu.flickrMap import flickrPics
from clickfu.geoHack import geoHack
from clickfu.googlemaps import googleMap
from clickfu.osm import osmEditMap, osmEditMapJOSM, osmViewMap
from clickfu.rosreestr import Rosreestr

MENU_NAME = "Click-fu"
RESOURCES_DIR = Path(__file__).parent / "resources"
ICONS_DIR = RESOURCES_DIR / "icons"


class MainPlugin:
    def __init__(self, iface):
        self.iface = iface
        self._web_actions = []
        self._help_action = None
        self._translator = None

    def initGui(self):
        if self._web_actions:
            return

        self._install_translator()
        parent = self.iface.mainWindow()
        plugin_icon = QIcon(str(ICONS_DIR / "clickfu_logo.svg"))
        separator = QAction(parent)
        separator.setSeparator(True)
        about_action = QAction(
            QgsApplication.getThemeIcon("mActionPropertiesWidget.svg"),
            QCoreApplication.translate("Click-Fu", "About"),
            parent,
        )
        about_action.setIconVisibleInMenu(True)
        about_action.triggered.connect(self.about)
        google_maps_action = googleMap(self.iface)
        google_maps_action.setIcon(QIcon(str(ICONS_DIR / "google_maps.svg")))
        google_maps_action.setIconVisibleInMenu(True)
        osm_view_action = osmViewMap(self.iface)
        osm_view_action.setIcon(QIcon(str(ICONS_DIR / "osm_logo.svg")))
        osm_view_action.setIconVisibleInMenu(True)
        self._web_actions = [
            google_maps_action,
            osm_view_action,
            osmEditMap(self.iface),
            osmEditMapJOSM(self.iface),
            flickrPics(self.iface),
            geoHack(self.iface),
            Rosreestr(self.iface),
            separator,
            about_action,
        ]
        for action in self._web_actions:
            self.iface.addPluginToWebMenu(MENU_NAME, action)

        for menu_action in self.iface.webMenu().actions():
            submenu = menu_action.menu()
            if submenu is not None and about_action in submenu.actions():
                submenu.setIcon(plugin_icon)
                menu_action.setIconVisibleInMenu(True)
                break

        self._help_action = QAction(plugin_icon, "Click-Fu", parent)
        self._help_action.setIconVisibleInMenu(True)
        self._help_action.triggered.connect(self.about)
        self.iface.pluginHelpMenu().addAction(self._help_action)

    def about(self):
        dialog = AboutDialog(
            __package__,
            self.iface.mainWindow(),
            components_path=RESOURCES_DIR / "components.json",
        )
        dialog.exec()
        dialog.deleteLater()

    def unload(self):
        tool = self.iface.mapCanvas().mapTool()
        if tool is not None and tool.parent() in self._web_actions:
            self.iface.actionPan().trigger()

        for action in self._web_actions:
            self.iface.removePluginWebMenu(MENU_NAME, action)
            action.deleteLater()
        self._web_actions.clear()

        if self._help_action is not None:
            self.iface.pluginHelpMenu().removeAction(self._help_action)
            self._help_action.deleteLater()
            self._help_action = None

        if self._translator is not None:
            QCoreApplication.removeTranslator(self._translator)
            self._translator = None

    def _install_translator(self):
        translator = QTranslator()
        if translator.load(
            QLocale(QgsApplication.locale()),
            "clickfu",
            "_",
            str(Path(__file__).parent / "i18n"),
        ) and QCoreApplication.installTranslator(translator):
            self._translator = translator
