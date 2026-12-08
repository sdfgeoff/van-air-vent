"""Add the four guard seats to the installed CAD assembly."""
import FreeCAD as A,Part
def add_seats(doc,washer):
    for i,(x,y) in enumerate([(x,y) for x in [-52.5,52.5] for y in [-52.5,52.5]],1):
        obj=doc.addObject('PartDesign::Feature',f'FanSeat{i}')
        shape=washer.copy();shape.translate(A.Vector(x,y,-42));obj.Shape=shape
