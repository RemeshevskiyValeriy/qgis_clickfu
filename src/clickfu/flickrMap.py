from clickfu.clickFuUtils import cfAction


class flickrPics(cfAction):
    def name(self):
        return "Flickr Maps"

    def desc(self):
        return "Show Flickr photos near point"

    def createURL(self, lat, long):
        url = f"http://www.flickr.com/map/?fLat={lat}&fLon={long}&zl=17"
        return url
