# UFO SIGHTING: investigación sobre las tendencias de la cultura OVNI

El fenómeno OVNI empezó a popularizarse en Estados Unidos tras la II Guerra Mundial y actualmente sigue generando, como mínimo, curiosidad en personal de todo el mundo, especialmente en los países de habla inglesa. 

En este proyecto pretendemos conocer un poco mejor la evolución de los avistamientos OVNIs y sus patrones más comunes.

## Dataset

* **Fuente:** [UFO Sightings (NUFORC)](https://www.kaggle.com/datasets/NUFORC/ufo-sightings?select=complete.csv)
* **Nº Filas:** 88.900 reports
* **Nº Columnas:** 11 columnas
* **Variables clave:** datetime, country, shape, duration, latitude, longitude.

## Preguntas
Para entender el fenómeno OVNI hemos considerado imprescindibles las cuestiones siguientes:

* ¿Qué países tienen mayor índice de avistamientos? ¿En qué puntos se concentran?

* ¿Cuándo hay más avistamientos? ¿Han variado en número a lo largo de los años? ¿Hay días/horas más comunes para ver OVNIs?

* Tipos de OVNIs ¿Existen patrones por país? ¿Y por año?

## Data Issues & Fixes
A continuación, se lista la colección de modificaciones efectuadas a los datos con vistas a un análisis más fiable y completo.

### 1. Data Cleaning (cleaning.py)

**Revisión general del DataFrame:**

Primera toma de contacto con el DataFrame. Esencial para futuras decisiones de limpieza.

* Creación de DataFrame que recoge para cada columna su tipo y total de elementos únicos, faltantes y duplicados.

* Cálculo del total de filas duplicadas een el DataFrame.

* Cálculo de valores más repetidos en cada columna.

**Nombres de columnas inadecuados:**

Nombres de columnas con espacios, paréntesis y otros símbolos inadecuados.

* Sustitución de espacios por barras bajas y eliminación de otros símbolos.

* Cambio a nombres más accesibles.
 
**Columnas en formato incorrecto:**

Todas las columnas están en formato *str*, limitando su uso.

* Parseado de columnas *datetime*, *duration_seconds* y *latitude* de *str* a *datetime64* y *Float64* con pandas *to_datetime* y *to_numeric*.

* Prevención de datos inconvertibles en columnas numéricas mediante conversión de cada elemento a *str* y eliminación de símbolos (varios elementos con formato '2`' o similar).

**Formato horario incorrecto:**

Algunas fechas contienen horas que llegan hasta 24:00, impidiendo su transformación a *datetime64*.

* Cambio de valores 24:00 a 00:00.

**Nombres de países ambiguos:**

Los países en la columna *country* aparecen en formato ISO alpha-2 y en minúscula, dificultando posterior corrección de *nulls*.

* Mapeado de nombres de países a su versión completa mediante un diccionario para mejor UX.

* Uso de *United Kingdom* para *gb* para mayor exactitud geográfica.


### 2. Data Featuring (featuring.py)

**División de fechas:**

La fecha y hora del avistamiento está en una única columna (formato *datetime64*). Necesidad de acceder a valores por separado.

* Separación de fecha y hora.

* Separación de día (*weekday*), mes y año.

* Columna adicional para diferenciar entre día y noche.

**Nulls en columna *country*:**

Falta de datos en la columna *country*, variable esencial para análisis geográfico.

* Mapeado con diccionario *state*-*country*.

* Reconocimiento de países en la columna *city* para posterior mapeado *city*-*country*.

**Valores numéricos ambiguos y nulls en columnna *duration_minutes*:**

Formato *str* no convertible a *Float64* por no contener valor exacto, además de mezcla de unidades temporales (segundos, minutos, horas o cantidades ambiguas).

* Detección de unidades temporales y transformación a minutos.

* Backup con columna *duration_seconds* para valores nulos.


**Eliminación de columnas innecesarias:**

Hay columnas que no aportan información o ya no son útiles. No hay necesidad de seguirlas manteniendo.

* Eliminación de columnas *city*, *state*, *comments* y *day_posted*.


## Pipe Line

### 1. Lectura de datos:

Se importan módulos y se cargan los datos de *complete_raw.csv* evitando filas con formatos incorrectos (aprox. 300). Contienen fecha y hora, ciudad, estado, país, forma, duración, comentario y coordenadas geográficas. Se comprueba que ha cargado correctamente.

### 2. Limpieza básica (cleaning.py):

Se normalizalizan nombres de columnas eliminando símbolos ( *()*, */*...) y cambiando espacios por *_*. Cambio de nombres a otros más adecuados. Parseado de fechas y conversión de *str* a *float* en los casos necesarios (*duration_secons* y *latitude*). Conversión de nombres de países no nulos de ISO alpha-2 minúscula a nombre completo (ej.: *gb* -> *Reino Unido*). Se inspeccionan los valores de *shape* para corregir inconsistencias (se concluye que no es necesario).

### 3. Featuring (featuring.py):

Se divide el contenido de *datetime* en columnas por *año*, *mes*, *día* (*str*), *década* y *hora*, añadiendo una columna adicional para determinar si la hora se corresponde con el día o la noche. Se rellenan valores nulos de la columna *country* mapeando primero con la columna *state* y luego con la columna *city* (los nulos restantes, 428, pasan a ser Unknown para evitar eliminar filas). 

Se convierte la columna *duration_minutes* a *float* reconociendo las unidades horarias en el texto de cada fila y con ayuda de *duration_seconds* como backup para rellenar nulos. Se elige como referente temporal a la columna *duration_minutes*. 

Se eliminan columnas sobrantes (*datetime*, *city*, *state*, *duration_seconds*, *comments* y *date_posted*) y guardado de datos limpios en *complete_clean.csv*.

### 4. Análisis / Visualización (viz.py)

Se crearon gráficos de distribución y conteo, incluyendo violin plots, countplots y series temporales para observar tendencias de los avistamientos en base a las preguntas anteriormente planteadas. 

## Hallazgos

Los datos se han estudiado según las preguntas iniciales. Previamente a cada parte del análisis se han expuesto una serie de hipótesis que han sido confirmada por los datos. 

* Hay muchos más avistamientos en Estados Unidos que en otros países (más de 70.000 más) y el top 5 se compone por países angloparlantes y México, posiblemente influenciados por el fenómeno estadounidense por cercanía tanto cultural como geográfica.

* La mayor parte de los avistamientos de Estados Unidos se concentran en las ciudades con mayor población, pero realmente hay casos por todo el país, incluso en zonas de desierto donde la población es escasa. La densidad de estos casos puede ser un signo de un ratio de avistamientos por habitante muy elevado.

* Los avistamientos son más comunes de noche (mayor facilidad para ver luces de aviones o satélites) y durante el fin de semana (cambio de rutina y desplazamiento a zonas rurales con cielo abierto y despejado). El intervalo de horas con más casos es de las 18/19 a la 1.

* La duración de los avistamientos suele durar de 15 segundos a 10 minutos (primer y tercer cuartiles), aunque la variación es bastante elevada (más de 5 horas). No parece haber relación entre la duración y el día.

* Los avistamientos por año aumentan conforme las películas de OVNIs ganan popularidad. La mayor crecida a nivel porcentual fue al inicio de los años 50 (estreno de primeras películas) y vemos gran irregularidad hasta finales de los 70, cuando se establece dentro de la cultura popular. En los 90 (vuelta al mainstream) la gráfica muestra otro pico, coincidiendo con en inicio de una tendencia de crecimiento (del total) que sigue aumentando.

* Los tipos de OVNIs tienden a repetirse tanto a lo largo de los años como en distintos países. Casualmente, los tipos más comunes son también los más comunes en las películas: círculos, óvalos, esferas, triángulos... Otro de los tipos más comunes son las luces y bolas de fuego, pudiendo relacionarse con la observación de meteoritos, estrellas fugaces, aviones o satélites.

## Estructura del Proyecto

* `src/` contiene funciones reutilizables (`io`, `cleaning`, `features`, `viz`)
* `main.py` ejecuta el pipeline end-to-end

## Replicación de Proyecto

* `pip install -r requirements.txt`
* Ejecutar pipeline: `python main.py`
* (Opcional) Abrir y ejecutar: `notebooks/eda.ipynb`

