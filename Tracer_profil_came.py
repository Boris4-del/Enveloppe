import numpy as np
import matplotlib.pyplot as plt


# ======================================================
# FONCTION D'ENTRÉE SÉCURISÉE
# ======================================================
def ask_value(name, default, vmin=None, vmax=None):
    prompt = f"{name} [défaut={default}"
    if vmin is not None and vmax is not None:
        prompt += f", domaine: {vmin} → {vmax}"
    prompt += "] : "

    val = input(prompt)
    if val.strip() == "":
        return default

    val = float(val)
    if vmin is not None and val < vmin:
        raise ValueError(f"{name} doit être ≥ {vmin}")
    if vmax is not None and val > vmax:
        raise ValueError(f"{name} doit être ≤ {vmax}")
    return val


# ======================================================
# ENTRÉE UTILISATEUR
# ======================================================
print("\n--- PARAMÈTRES DE LA CAME ---")

hmax = ask_value("Levée maximale hmax (mm)", 20.0, 1)
theta1 = ask_value("Angle de montée θ1 (°)", 120.0, 10, 180)
theta2 = ask_value("Angle de plateau θ2 (°)", 40.0, 0, 180)
theta3 = ask_value("Angle de descente θ3 (°)", 120.0, 10, 180)

theta4 = 360 - (theta1 + theta2 + theta3)
if theta4 < 0:
    raise ValueError("La somme θ1 + θ2 + θ3 doit être ≤ 360°")

R0 = ask_value("Rayon de base R0 (mm)", 50.0, 10)
rg = ask_value("Rayon du galet rg (mm)", 10.0, 0)

print("\nType de suiveur :")
print(" 1 → Galet")
print(" 2 → Plateau")
choice = input("Choix [défaut=1] : ")
if choice.strip() == "":
    choice = "1"

type_suiveur = "galet" if choice == "1" else "plateau"


# ======================================================
# LOI DE LEVÉE h(θ)
# ======================================================
def h_theta(theta):
    if 0 <= theta <= theta1 / 2:
        return 2 * hmax * theta ** 2 / theta1 ** 2
    elif theta1 / 2 < theta <= theta1:
        return hmax - 2 * hmax * (theta1 - theta) ** 2 / theta1 ** 2
    elif theta1 < theta <= theta1 + theta2:
        return hmax
    elif theta1 + theta2 < theta <= theta1 + theta2 + theta3 / 2:
        return hmax - 2 * hmax * (theta - (theta1 + theta2)) ** 2 / theta3 ** 2
    elif theta1 + theta2 + theta3 / 2 < theta <= theta1 + theta2 + theta3:
        return 2 * hmax * (theta1 + theta2 + theta3 - theta) ** 2 / theta3 ** 2
    else:
        return 0


def h_prime(theta):
    if 0 <= theta <= theta1 / 2:
        return 4 * hmax * theta / theta1 ** 2
    elif theta1 / 2 < theta <= theta1:
        return 4 * hmax * (theta1 - theta) / theta1 ** 2
    elif theta1 < theta <= theta1 + theta2:
        return 0
    elif theta1 + theta2 < theta <= theta1 + theta2 + theta3 / 2:
        return -4 * hmax * (theta - (theta1 + theta2)) / theta3 ** 2
    elif theta1 + theta2 + theta3 / 2 < theta <= theta1 + theta2 + theta3:
        return -4 * hmax * (theta1 + theta2 + theta3 - theta) / theta3 ** 2
    else:
        return 0


# ======================================================
# CALCUL DU PROFIL
# ======================================================
theta_deg = np.linspace(0, 360, 2000)
theta_rad = np.deg2rad(theta_deg)

x, y, hvals = [], [], []

for th, thr in zip(theta_deg, theta_rad):
    h = h_theta(th)
    hp = h_prime(th) * np.pi / 180  # conversion mm/°

    rho = R0 + h
    denom = np.sqrt(rho ** 2 + hp ** 2)

    if type_suiveur == "galet":
        xc = rho * np.cos(thr) - rg * (hp * np.sin(thr) + rho * np.cos(thr)) / denom
        yc = rho * np.sin(thr) - rg * (hp * np.cos(thr) - rho * np.sin(thr)) / denom
    else:  # plateau
        xc = rho * np.sin(thr) + hp * np.cos(thr)
        yc = rho * np.cos(thr) - hp * np.sin(thr)

    x.append(xc)
    y.append(yc)
    hvals.append(h)

# ======================================================
# TRACÉS
# ======================================================
plt.figure(figsize=(12, 5))

# Loi de levée
plt.subplot(1, 2, 1)
plt.plot(theta_deg, hvals, 'b')
plt.xlabel("θ (°)")
plt.ylabel("h (mm)")
plt.title("Loi de levée parabolique")
plt.grid(True)

# Profil de came
plt.subplot(1, 2, 2)
plt.plot(x, y, 'r', linewidth=2)
plt.axis('equal')
plt.xlabel("x (mm)")
plt.ylabel("y (mm)")
plt.title(f"Profil de came – suiveur à {type_suiveur}")
plt.grid(True)

plt.tight_layout()
plt.show()
