import Viewer from 'viewerjs'
import 'viewerjs/dist/viewer.css'

const viewers = new WeakMap()

function updateViewer(element) {
    const viewer = viewers.get(element)
    if (viewer) {
        viewer.update()
    } else if (element.querySelector('img')) {
        viewers.set(element, new Viewer(element))
    }
}

export default {
    mounted: updateViewer,
    updated: updateViewer,
    beforeUnmount(element) {
        viewers.get(element)?.destroy()
        viewers.delete(element)
    }
}
