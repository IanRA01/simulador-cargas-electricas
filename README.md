# Simulador de Cargas Eléctricas, Fuerzas y Campo Eléctrico

**Desarrollado por:**
- Romero Alfaro Ian

## Acceso al Simulador en Línea
El simulador se encuentra desplegado en la nube utilizando Streamlit Community Cloud. Puede acceder a la versión completamente funcional sin necesidad de instalación a través del siguiente enlace:
[Abrir Simulador de Cargas Eléctricas](https://simulador-cargas-electricas-icadbeudsokt4iww9mxpcp.streamlit.app/)

## Descripción General
Herramienta interactiva hecha en Python para modelar arreglos de cargas eléctricas puntuales en 1D y 2D. A partir de la magnitud con signo y la posición de cada carga definida por el usuario, el programa calcula las distancias y fuerzas individuales sobre una carga seleccionada, obtiene la fuerza neta por superposición vectorial (con magnitud, sentido en 1D o dirección y componentes en 2D), evalúa el campo eléctrico resultante en puntos específicos y despliega todo el sistema en un plano cartesiano junto con los resultados numéricos debajo.

## Lenguaje y Librerías
El desarrollo está escrito en **Python 3** y se apoya en las siguientes librerías:
- **Streamlit:** Estructura la aplicación web con un encabezado principal, un panel superior de ajustes con pestañas (**Definir Cargas** y **Definir Puntos de Campo**), controles deslizables (*sliders*) y pestañas de resultados (**Fuerza Eléctrica** y **Campo Eléctrico**) ubicadas debajo de la gráfica.
- **NumPy:** Construye las mallas de coordenadas necesarias para trazar el mapa vectorial del campo eléctrico.
- **Matplotlib:** Genera la gráfica del sistema con ejes, unidades, etiquetas, cargas distinguidas por signo, vectores de fuerza y campo, proyecciones de componentes y leyenda sin encimamientos.
- **Math:** Resuelve raíces cuadradas para distancias y magnitudes, funciones trigonométricas (`atan2`, `cos`, `sin`) y conversión de ángulos.

## Ejecución Local
Para correr el simulador en tu equipo:
1. Contar con **Python 3.8 o superior** instalado.
2. Abrir una consola o terminal dentro de la carpeta del proyecto.
3. Instalar las librerías requeridas mediante:
   `pip install streamlit numpy matplotlib`
4. Ubicarse en el directorio donde se guarda `simulador_cargas.py`.
5. Lanzar la aplicación con:
   `python -m streamlit run simulador_cargas.py`
6. Esperar a que se abra automáticamente la ventana en el navegador web.

## Guía Rápida y Casos de Prueba
Para comprobar el comportamiento del simulador en los tres escenarios solicitados:
- **Caso 1D:** En **Ajustes del Sistema**, elegir el espacio `1D`, ajustar la cantidad de cargas con el *slider* (al menos 2), ingresar los valores con signo y posiciones en `x`, seleccionar la carga objetivo y revisar en la pestaña **Fuerza Eléctrica** la magnitud, componente $F_x$ y sentido (`Hacia la derecha (+x)` o `Hacia la izquierda (-x)`).
- **Caso 2D:** Cambiar el espacio a `2D`, usar el *slider* para definir al menos 3 cargas y colocarlas en el plano $(x, y)$ desde la pestaña **Definir Cargas**. Al elegir la carga a analizar, se muestran las distancias, contribuciones individuales, magnitud de fuerza neta, ángulo en grados y componentes $F_x$ y $F_y$.
- **Caso de Campo Eléctrico:** Definir al menos 3 puntos en la pestaña **Definir Puntos de Campo** (en posiciones distintas a las cargas) y revisar en la pestaña **Campo Eléctrico** la magnitud y componentes ($E_x$ en 1D; $E_x$ y $E_y$ en 2D) de cada punto, además de los vectores morados y el mapa de campo en la gráfica.

## Fundamento de los Cálculos
Los cálculos del simulador se basan en las siguientes expresiones:
- **Ley de Coulomb:** Calcula la magnitud de la fuerza entre pares de cargas mediante $F = k\frac{|q_1 q_2|}{r^2}$, empleando $k = 8.99 \times 10^9\text{ N}\cdot\text{m}^2/\text{C}^2$ y asignando el signo de interacción según el producto de las cargas.
- **Superposición y Fuerza Neta:** Para hallar la fuerza total sobre una partícula objetivo, se suman vectorialmente las contribuciones de todas las demás cargas: $\vec{F}_{neta}=\sum\vec{F}_i$. Para lograrlo programáticamente, la fuerza individual se divide en componentes ortogonales ( $F_x=F\cos(\theta)$ y $F_y=F\sin(\theta)$ ).
- **Campo Eléctrico:** La contribución al campo eléctrico provista por cada carga en un punto específico se obtiene con $E=k\frac{|q|}{r^2}$. El campo vectorial total sobre la coordenada dada es $\vec{E}_{total}=\sum\vec{E}_i$.

## Controles y Validaciones
Para evitar resultados inconsistentes o errores matemáticos, el programa incluye:
- Entradas numéricas en los campos de carga y coordenadas.
- Bloqueo con mensaje de alerta si dos cargas comparten exactamente la misma posición.
- Exclusión de la interacción de una carga consigo misma y omisión del cálculo de campo cuando la distancia es cero ($r=0$) para prevenir divisiones entre cero.
- Ajuste a cero de magnitudes menores a $1\times10^{-12}$ para eliminar residuos de punto flotante.

## Elementos Visuales
En **Visualización del Sistema** (gráfica superior) y **Resultados Numéricos** (pestañas inferiores), la información se representa así:
- **Cargas Eléctricas:** Círculos en tono rojo carmesí para cargas positivas (`+`), azul intenso para cargas negativas (`−`) y gris para cargas de $0\text{ C}$, indicando su etiqueta (`q1`, `q2`, etc.) y marcando la carga objetivo.
- **Fuerza Neta:** Flecha naranja intensa que parte desde la carga analizada en la dirección de la fuerza resultante.
- **Componentes de Fuerza (Opcional en 2D):** Líneas discontinuas en ámbar ($F_x$) y verde azulado ($F_y$) que muestran la descomposición vectorial.
- **Vectores de Campo Eléctrico:** Rombos oscuros para los puntos de campo (`P1`, `P2`, ...) de los cuales salen flechas moradas indicando el campo total en cada punto, con líneas punteadas opcionales en azul celeste ($E_x$) y rosa ($E_y$) en 2D.
- **Mapa de Campo Vectorial (Opcional):** Flechas grises semitransparentes distribuidas en el dominio que ilustran la orientación general del campo.
