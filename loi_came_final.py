import win32com.client
import math

# Connexion à CATIA
catia = win32com.client.Dispatch("CATIA.Application")
documents = catia.Documents
partDocument = documents.Add("Part")
part = partDocument.Part
hybridBodies = part.HybridBodies

# Créer un set géométrique pour la courbe
try:
    set_geo = hybridBodies.Item("Loi_Came")
except:
    set_geo = hybridBodies.Add()
    set_geo.Name = "Loi_Came"

# Créer un sketch dans le plan XY
originElements = part.OriginElements
xyPlane = originElements.PlaneXY
sketch = set_geo.HybridSketches.Add(xyPlane)
sketch.Name = "Profil_Came"

# Ouvrir l’édition du sketch
factory2D = sketch.OpenEdition()

# Données (angle en degrés, levée en mm)
data = [
    (0, 0),
    (90, 0),
    (120, 0),
    (150, 4.5),
    (180, 5.8),
    (210, 4.5),
    (240, 0),
    (270, 0),
    (360, 0)
]

# Conversion en coordonnées cartésiennes
points = []
for angle_deg, r in data:
    theta = math.radians(angle_deg)
    x = r * math.cos(theta)
    y = r * math.sin(theta)
    points.append(factory2D.CreatePoint(x, y))

# Relier les points par une spline
factory2D.CreateSpline(points)

# Fermer l’édition du sketch
sketch.CloseEdition()
part.Update()

print("✅ Courbe polaire de la came tracée avec succès !")
