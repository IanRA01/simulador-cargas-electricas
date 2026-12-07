import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import math

K = 8.99e9


class Carga:
    def __init__(self, q, x, y=0.0):
        self.q = q
        self.x = x
        self.y = y


def calcular_fuerza(c1, c2):
    r = math.sqrt((c2.x - c1.x) ** 2 + (c2.y - c1.y) ** 2)
    if r == 0:
        return 0.0, 0.0

    f_mag = K * abs(c1.q * c2.q) / (r ** 2)
    theta = math.atan2(c2.y - c1.y, c2.x - c1.x)

    if c1.q * c2.q > 0:
        f_mag = -f_mag

    fx = f_mag * math.cos(theta)
    fy = f_mag * math.sin(theta)
    return fx, fy


def calcular_campo(cargas, px, py):
    ex = 0.0
    ey = 0.0
    for c in cargas:
        r = math.sqrt((px - c.x) ** 2 + (py - c.y) ** 2)
        if r == 0:
            continue
        e_mag = K * abs(c.q) / (r ** 2)
        theta = math.atan2(py - c.y, px - c.x)
        if c.q < 0:
            e_mag = -e_mag
        ex += e_mag * math.cos(theta)
        ey += e_mag * math.sin(theta)
    return ex, ey


st.set_page_config(
    page_title="Simulador de Cargas Eléctricas",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 3.4rem;
            padding-bottom: 3rem;
            max-width: 1180px;
        }
        .app-main-title {
            font-size: 2.15rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin-bottom: 0.75rem;
            padding-bottom: 0.35rem;
            border-bottom: 2px solid rgba(148, 163, 184, 0.3);
        }
        hr {
            margin-top: 0.85rem !important;
            margin-bottom: 0.55rem !important;
        }
        [data-testid="stHeading"] h3 {
            margin-top: 0rem !important;
            padding-top: 0rem !important;
            margin-bottom: 0.4rem !important;
        }
        [data-testid="stMarkdownContainer"] p {
            font-size: 1.15rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- PANEL SUPERIOR DE CONFIGURACIÓN ---
st.markdown('<div class="app-main-title">Simulador de Cargas Eléctricas</div>', unsafe_allow_html=True)
st.markdown("#### Ajustes del Sistema")

c_ctrl1, c_ctrl2, c_ctrl3, c_ctrl4 = st.columns([1.2, 1.4, 1.5, 1.9])
with c_ctrl1:
    modo = st.radio("Espacio:", ["1D", "2D"], horizontal=True)
with c_ctrl2:
    num_cargas = st.slider("Cantidad de cargas:", min_value=2, max_value=10, value=3)
with c_ctrl3:
    num_puntos = st.slider("Puntos de campo:", min_value=3, max_value=10, value=3)
with c_ctrl4:
    idx_analisis = (
        st.selectbox(
            "Carga sobre la que se calcula la fuerza:",
            options=list(range(1, num_cargas + 1)),
            format_func=lambda idx: f"Carga q{idx}",
        )
        - 1
    )

c_vis1, c_vis2, c_vis3 = st.columns(3)
with c_vis1:
    mostrar_mapa = st.checkbox("Mapa de campo vectorial", value=True)
with c_vis2:
    mostrar_comp_fuerza = st.checkbox("Componentes de fuerza", value=True)
with c_vis3:
    mostrar_comp_campo = st.checkbox("Componentes de campo eléctrico", value=True)

tab_cfg_cargas, tab_cfg_puntos = st.tabs(["Definir Cargas", "Definir Puntos de Campo"])

cargas = []
with tab_cfg_cargas:
    cols_q = st.columns(min(num_cargas, 4))
    for i in range(num_cargas):
        with cols_q[i % len(cols_q)]:
            st.markdown(f"**Carga q{i+1}**")
            q = st.number_input(
                f"q{i+1} (C)",
                value=1e-6 if i % 2 == 0 else -1e-6,
                format="%.2e",
                key=f"q_{i}",
            )
            x = st.number_input(f"x q{i+1} (m)", value=float((i - 1) * 2), key=f"x_{i}")
            y = 0.0
            if modo == "2D":
                y = st.number_input(f"y q{i+1} (m)", value=float(i), key=f"y_{i}")
            cargas.append(Carga(q, x, y))

puntos_campo = []
with tab_cfg_puntos:
    cols_p = st.columns(min(num_puntos, 4))
    for i in range(num_puntos):
        with cols_p[i % len(cols_p)]:
            st.markdown(f"**Punto P{i+1}**")
            px = st.number_input(f"x P{i+1} (m)", value=float(i * 2 - 1), key=f"px_{i}")
            py = 0.0
            if modo == "2D":
                py = st.number_input(f"y P{i+1} (m)", value=float(i + 1) * 0.5, key=f"py_{i}")
            puntos_campo.append((px, py))

st.divider()

# Validación de posiciones duplicadas entre cargas
posiciones_cargas = set()
for i, c in enumerate(cargas):
    if (c.x, c.y) in posiciones_cargas:
        st.error(
            f"Error: La carga q{i+1} está en la misma posición ({c.x}, {c.y}) m que otra carga. "
            "Modifica las coordenadas para continuar."
        )
        st.stop()
    posiciones_cargas.add((c.x, c.y))

carga_objetivo = cargas[idx_analisis]

# --- CÁLCULOS DE FUERZA INDIVIDUAL Y FUERZA NETA ---
fx_neta, fy_neta = 0.0, 0.0
fuerzas_individuales = []

for i, c in enumerate(cargas):
    if i != idx_analisis:
        fx_i, fy_i = calcular_fuerza(carga_objetivo, c)
        mag_i = math.sqrt(fx_i ** 2 + fy_i ** 2)
        dist_i = math.sqrt((c.x - carga_objetivo.x) ** 2 + (c.y - carga_objetivo.y) ** 2)
        if mag_i < 1e-12:
            fx_i, fy_i, mag_i = 0.0, 0.0, 0.0
        fx_neta += fx_i
        fy_neta += fy_i
        fuerzas_individuales.append((i, dist_i, fx_i, fy_i, mag_i))

f_neta_mag = math.sqrt(fx_neta ** 2 + fy_neta ** 2)
if f_neta_mag < 1e-12:
    fx_neta = 0.0
    fy_neta = 0.0
    f_neta_mag = 0.0

angulo_deg = None
sentido_1d = "Nula / En equilibrio"
if f_neta_mag > 0:
    angulo_deg = math.degrees(math.atan2(fy_neta, fx_neta))
    if angulo_deg < 0:
        angulo_deg += 360
    if fx_neta > 0:
        sentido_1d = "Hacia la derecha (+x)"
    elif fx_neta < 0:
        sentido_1d = "Hacia la izquierda (-x)"

# --- CÁLCULOS DE CAMPO ELÉCTRICO ---
datos_campo = []
for i, (px, py) in enumerate(puntos_campo):
    ex, ey = calcular_campo(cargas, px, py)
    mag = math.sqrt(ex ** 2 + ey ** 2)
    if mag < 1e-12:
        ex, ey, mag = 0.0, 0.0, 0.0
    datos_campo.append((px, py, ex, ey, mag))

# --- ÁREA PRINCIPAL: GRÁFICA ARRIBA Y RESULTADOS DEBAJO ---
st.subheader("Visualización del Sistema")

plt.style.use("default")
fig, ax = plt.subplots(figsize=(10, 6.8))
fig.patch.set_facecolor("#ffffff")
ax.set_facecolor("#fcfcfd")

ax.set_title(
    f"Distribución de Cargas, Fuerza Neta en q{idx_analisis+1} y Campo Eléctrico ({modo})",
    fontsize=13,
    fontweight="bold",
    pad=15,
    color="#0f172a",
)

all_x_calc = [c.x for c in cargas] + [p[0] for p in puntos_campo]
all_y_calc = [c.y for c in cargas] + [p[1] for p in puntos_campo] if modo == "2D" else [0.0]

rango_x = max(all_x_calc) - min(all_x_calc)
rango_y = max(all_y_calc) - min(all_y_calc) if modo == "2D" else 0.0
rango_max = max(rango_x, rango_y)
if rango_max == 0:
    rango_max = 2.0

margen_x = max(rango_max * 0.32, 1.0)
lim_x_min = min(all_x_calc) - margen_x
lim_x_max = max(all_x_calc) + margen_x

if modo == "2D":
    margen_y = max(rango_max * 0.32, 1.0)
    lim_y_min = min(all_y_calc) - margen_y
    lim_y_max = max(all_y_calc) + margen_y
else:
    lim_y_min = -1.8
    lim_y_max = 1.8

# Mapa de campo eléctrico
if mostrar_mapa:
    if modo == "2D":
        X_grid, Y_grid = np.meshgrid(
            np.linspace(lim_x_min, lim_x_max, 18),
            np.linspace(lim_y_min, lim_y_max, 18),
        )
        Ex_grid = np.zeros_like(X_grid)
        Ey_grid = np.zeros_like(Y_grid)

        for r_idx in range(X_grid.shape[0]):
            for c_idx in range(X_grid.shape[1]):
                ex_g, ey_g = calcular_campo(cargas, X_grid[r_idx, c_idx], Y_grid[r_idx, c_idx])
                mag_g = math.sqrt(ex_g ** 2 + ey_g ** 2)
                if mag_g > 0:
                    Ex_grid[r_idx, c_idx] = ex_g / mag_g
                    Ey_grid[r_idx, c_idx] = ey_g / mag_g

        ax.quiver(
            X_grid,
            Y_grid,
            Ex_grid,
            Ey_grid,
            color="#94a3b8",
            alpha=0.45,
            pivot="middle",
            scale=28,
            zorder=1,
        )
    else:
        X_grid = np.linspace(lim_x_min, lim_x_max, 24)
        Y_grid = np.zeros_like(X_grid)
        Ex_grid = np.zeros_like(X_grid)
        Ey_grid = np.zeros_like(X_grid)

        for idx_g in range(len(X_grid)):
            ex_g, _ = calcular_campo(cargas, X_grid[idx_g], 0.0)
            mag_g = abs(ex_g)
            if mag_g > 0:
                Ex_grid[idx_g] = ex_g / mag_g

        ax.quiver(
            X_grid,
            Y_grid,
            Ex_grid,
            Ey_grid,
            color="#94a3b8",
            alpha=0.5,
            pivot="middle",
            scale=24,
            zorder=1,
        )

# Dibujo de cargas puntuales diferenciadas por signo
tiene_pos = False
tiene_neg = False
tiene_neu = False

for i, c in enumerate(cargas):
    if c.q > 0:
        color_c = "#e11d48"
        signo_txt = "+"
        tiene_pos = True
    elif c.q < 0:
        color_c = "#1d4ed8"
        signo_txt = "−"
        tiene_neg = True
    else:
        color_c = "#64748b"
        signo_txt = "0"
        tiene_neu = True

    borde_c = "#0f172a" if i == idx_analisis else "#ffffff"
    grosor_borde = 2.6 if i == idx_analisis else 1.5
    ax.scatter(
        c.x,
        c.y,
        c=color_c,
        s=420,
        edgecolors=borde_c,
        linewidths=grosor_borde,
        zorder=5,
    )
    ax.text(
        c.x,
        c.y,
        signo_txt,
        color="white",
        fontsize=14,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=6,
    )
    etiqueta_carga = f"q{i+1} [Obj]" if i == idx_analisis else f"q{i+1}"
    ax.text(
        c.x + rango_max * 0.025,
        c.y + rango_max * 0.025,
        etiqueta_carga,
        fontsize=10.5,
        fontweight="bold",
        color="#0f172a",
        zorder=6,
    )

# Dibujo de puntos de campo eléctrico
for i, (px, py) in enumerate(puntos_campo):
    ax.scatter(
        px,
        py,
        c="#0f172a",
        marker="D",
        s=50,
        zorder=4,
    )
    ax.text(
        px + rango_max * 0.025,
        py - rango_max * 0.045,
        f"P{i+1}",
        fontsize=9.5,
        fontweight="bold",
        color="#1e293b",
        zorder=5,
    )

# Vector de fuerza neta y componentes
fx_visual = 0.0
fy_visual = 0.0
if f_neta_mag > 0:
    factor_fuerza = (rango_max * 0.38) / f_neta_mag
    fx_visual = fx_neta * factor_fuerza
    fy_visual = fy_neta * factor_fuerza

    ax.annotate(
        "",
        xy=(carga_objetivo.x + fx_visual, carga_objetivo.y + fy_visual),
        xytext=(carga_objetivo.x, carga_objetivo.y),
        arrowprops=dict(arrowstyle="-|>", color="#ea580c", lw=3.2, mutation_scale=22),
        zorder=7,
    )

    if modo == "2D" and mostrar_comp_fuerza:
        ax.plot(
            [carga_objetivo.x, carga_objetivo.x + fx_visual],
            [carga_objetivo.y, carga_objetivo.y],
            color="#d97706",
            linestyle="--",
            linewidth=2,
            zorder=4,
        )
        ax.plot(
            [carga_objetivo.x + fx_visual, carga_objetivo.x + fx_visual],
            [carga_objetivo.y, carga_objetivo.y + fy_visual],
            color="#0d9488",
            linestyle="--",
            linewidth=2,
            zorder=4,
        )

# Vectores de campo eléctrico en puntos evaluados
for px, py, ex, ey, mag in datos_campo:
    if mag == 0:
        continue
    factor_campo = (rango_max * 0.28) / mag
    ex_v = ex * factor_campo
    ey_v = ey * factor_campo

    ax.annotate(
        "",
        xy=(px + ex_v, py + ey_v),
        xytext=(px, py),
        arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=2.2, mutation_scale=16),
        zorder=5,
    )

    if modo == "2D" and mostrar_comp_campo:
        ax.plot(
            [px, px + ex_v],
            [py, py],
            color="#0284c7",
            linestyle=":",
            linewidth=1.6,
            zorder=3,
        )
        ax.plot(
            [px + ex_v, px + ex_v],
            [py, py + ey_v],
            color="#db2777",
            linestyle=":",
            linewidth=1.6,
            zorder=3,
        )

# Ajuste dinámico de límites
lim_x_max = max(lim_x_max, carga_objetivo.x + fx_visual + margen_x)
lim_x_min = min(lim_x_min, carga_objetivo.x + fx_visual - margen_x)
for px, py, ex, ey, mag in datos_campo:
    if mag > 0:
        fc = (rango_max * 0.28) / mag
        lim_x_max = max(lim_x_max, px + (ex * fc) + margen_x)
        lim_x_min = min(lim_x_min, px + (ex * fc) - margen_x)

ax.axhline(0, color="#334155", linewidth=1.1, zorder=2)
ax.set_xlim(lim_x_min, lim_x_max)
ax.set_xlabel("Eje X (m)", fontsize=11, color="#0f172a")

if modo == "2D":
    lim_y_max = max(lim_y_max, carga_objetivo.y + fy_visual + margen_y)
    lim_y_min = min(lim_y_min, carga_objetivo.y + fy_visual - margen_y)
    for px, py, ex, ey, mag in datos_campo:
        if mag > 0:
            fc = (rango_max * 0.28) / mag
            lim_y_max = max(lim_y_max, py + (ey * fc) + margen_y)
            lim_y_min = min(lim_y_min, py + (ey * fc) - margen_y)

    ax.set_ylim(lim_y_min, lim_y_max)
    ax.axvline(0, color="#334155", linewidth=1.1, zorder=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, color="#cbd5e1", linestyle="--", linewidth=0.6, alpha=0.8)
    ax.set_ylabel("Eje Y (m)", fontsize=11, color="#0f172a")
else:
    ax.set_ylim(lim_y_min, lim_y_max)
    ax.get_yaxis().set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["top"].set_visible(False)
    ax.grid(axis="x", color="#cbd5e1", linestyle="--", linewidth=0.6, alpha=0.8)

ax.set_aspect("equal", adjustable="box")

# Leyenda limpia y sin encimamientos
leyenda_items = []
if tiene_pos:
    leyenda_items.append(
        Line2D([0], [0], marker="o", color="w", label="Carga positiva (+)",
               markerfacecolor="#e11d48", markeredgecolor="#ffffff", markeredgewidth=1, markersize=9.5)
    )
if tiene_neg:
    leyenda_items.append(
        Line2D([0], [0], marker="o", color="w", label="Carga negativa (−)",
               markerfacecolor="#1d4ed8", markeredgecolor="#ffffff", markeredgewidth=1, markersize=9.5)
    )
if tiene_neu:
    leyenda_items.append(
        Line2D([0], [0], marker="o", color="w", label="Carga neutra (0 C)",
               markerfacecolor="#64748b", markeredgecolor="#ffffff", markeredgewidth=1, markersize=9.5)
    )
if len(puntos_campo) > 0:
    leyenda_items.append(
        Line2D([0], [0], marker="D", color="w", label="Punto de campo",
               markerfacecolor="#0f172a", markersize=7.5)
    )
if f_neta_mag > 0:
    leyenda_items.append(Line2D([0], [0], color="#ea580c", lw=2.8, label="Fuerza neta (F)"))
    if modo == "2D" and mostrar_comp_fuerza:
        leyenda_items.append(Line2D([0], [0], color="#d97706", lw=2, linestyle="--", label="Componente Fx"))
        leyenda_items.append(Line2D([0], [0], color="#0d9488", lw=2, linestyle="--", label="Componente Fy"))
if any(item[4] > 0 for item in datos_campo):
    leyenda_items.append(Line2D([0], [0], color="#7c3aed", lw=2.2, label="Campo eléctrico (E)"))
    if modo == "2D" and mostrar_comp_campo:
        leyenda_items.append(Line2D([0], [0], color="#0284c7", lw=1.8, linestyle=":", label="Componente Ex"))
        leyenda_items.append(Line2D([0], [0], color="#db2777", lw=1.8, linestyle=":", label="Componente Ey"))

ax.legend(
    handles=leyenda_items,
    loc="upper right",
    frameon=True,
    facecolor="#ffffff",
    edgecolor="#cbd5e1",
    fontsize=8.8,
    labelspacing=0.65,
    borderpad=0.65,
)

plt.tight_layout()
st.pyplot(fig)

st.divider()
st.markdown("### Resultados Numéricos")
tab_f, tab_e = st.tabs(["Fuerza Eléctrica", "Campo Eléctrico"])

with tab_f:
    st.write(f"**Carga analizada:** `q{idx_analisis+1}` (${carga_objetivo.q:.2e}\\ C$)")
    st.write(f"**Fuerza neta:** ${f_neta_mag:.2e}\\ N$")
    if modo == "1D":
        st.write(f"**Sentido:** {sentido_1d}")
        st.write(f"**Componente $F_x$:** ${fx_neta:.2e}\\ N$")
    else:
        if angulo_deg is not None:
            st.write(f"**Dirección:** ${angulo_deg:.2f}^\\circ$")
        else:
            st.write("**Dirección:** No definida ($F = 0$)")
        st.write(f"**Componente $F_x$:** ${fx_neta:.2e}\\ N$ | **Componente $F_y$:** ${fy_neta:.2e}\\ N$")

    st.markdown("---")
    st.markdown("**Contribuciones individuales y distancias:**")
    for idx_otro, dist_i, fx_i, fy_i, mag_i in fuerzas_individuales:
        interaccion = "Atracción" if (carga_objetivo.q * cargas[idx_otro].q < 0) else "Repulsión"
        if carga_objetivo.q == 0 or cargas[idx_otro].q == 0:
            interaccion = "Nula"
        comp_txt = (
            f"$F_x = {fx_i:.2e}\\ N$, $F_y = {fy_i:.2e}\\ N$"
            if modo == "2D"
            else f"$F_x = {fx_i:.2e}\\ N$"
        )
        st.write(
            f"**Desde $q_{{{idx_otro+1}}}$** ({interaccion}, $r = {dist_i:.2f}\\ m$): "
            f"$|F| = {mag_i:.2e}\\ N$ ({comp_txt})"
        )

with tab_e:
    for i, (px, py, ex, ey, mag) in enumerate(datos_campo):
        coord_txt = f"$({px:.2f}, {py:.2f})\\ m$" if modo == "2D" else f"$x = {px:.2f}\\ m$"
        comp_e_txt = (
            f"**Componente $E_x$:** ${ex:.2e}\\ N/C$ | **Componente $E_y$:** ${ey:.2e}\\ N/C$"
            if modo == "2D"
            else f"**Componente $E_x$:** ${ex:.2e}\\ N/C$"
        )
        st.write(f"**Punto {i+1}** en {coord_txt}: **Magnitud** $= {mag:.2e}\\ N/C$")
        st.write(comp_e_txt)
        st.write("")