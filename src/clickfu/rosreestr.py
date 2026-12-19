# contrib by ANAT01

from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsPointXY,
)

from clickfu.clickFuUtils import cfAction


class Rosreestr(cfAction):
    def name(self):
        return "Rosreestr PKK"

    def desc(self):
        return "Goto Location on Rosreestr PKK"

    def createURL(self, lat, long):
        transform = QgsCoordinateTransform(
            QgsCoordinateReferenceSystem.fromEpsgId(4326),
            QgsCoordinateReferenceSystem.fromEpsgId(3857),
            self.canvas.mapSettings().transformContext(),
        )
        point = transform.transform(QgsPointXY(long, lat))
        return (
            "https://nspd.gov.ru/map?thematic=PKK&theme_id=1&zoom=18"
            f"&coordinate_x={point.x():.2f}&coordinate_y={point.y():.2f}"
            "&is_copy_url=true"
        )
