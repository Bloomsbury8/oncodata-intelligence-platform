# Sistema de diseño editorial de OncoData

El contenido científico vive en Quarto y el sistema visual en este directorio. La
documentación no es una colección de páginas con estilos independientes.

## Fuentes de verdad

| Archivo | Responsabilidad |
| --- | --- |
| `tokens.json` | Paleta, roles semánticos, escala tipográfica, geometría, espaciado y reglas de rotación. |
| `../oncodata-editorial.scss` | Componentes HTML sobre el marcado nativo de Quarto: tablas, matrices, figuras, callouts, citas, código, navegación e impresión. |
| `diagrams/*.json` | Contenido, composición y relaciones de las figuras, sin colores hexadecimales propios. |
| `generate.py` | Compilador de tokens SCSS y SVG autónomos. Estándar Python 3 (sin paquetes adicionales). |
| `font-metrics.json` | Avances en em de Inter regular/negrita, derivados de Inter bajo SIL OFL; permiten calcular saltos de línea sin depender de las fuentes instaladas. |

Los ficheros `tokens.scss` y `../figures/*.svg` son **generados** y se mantienen
versionados para que `quarto render` funcione también sin ejecutar Python. No se
editan manualmente. Los ocho diagramas conceptuales iniciales emplean una
composición vectorial explícita con marcos reutilizables, como un Venn o un
mapa de relaciones; los diagramas de arquitectura emplean una disposición
automática por filas. Se conserva la geometría específica de cada composición,
pero la presentación procede de los mismos tokens. Una modificación sustancial
del tamaño de letra en las escenas de composición libre requiere comprobar
también sus posiciones (no se reordenan automáticamente los mapas o el Venn).

## Cabecera y jerarquía editorial

El nombre del proyecto se obtiene de `book.title` en `_quarto.yml`. El filtro
`editorial.lua` lo pasa a la plantilla parcial `title-block.html` para mostrarlo
antes del título de cada capítulo. En la portada se utiliza directamente su H1,
sin repetir el nombre. La plantilla conserva los campos estándar de subtítulo,
categorías, descripción y metadatos de Quarto. No se requiere editar los QMD.

Los tamaños de capítulo, sección, subsección, apartado, pies de figura y tablas
se definen en los mismos tokens que los tamaños de las tarjetas y el texto
general. Se conserva la escala específica de impresión y la de los SVG
autónomos; las figuras HTML utilizan la escala editorial compartida.

## Cambiar el estilo

Desde la raíz del repositorio:

```bash
python3 docs/design/generate.py
python3 docs/design/generate.py --check
python3 docs/design/test_design.py
quarto render docs
```

Al modificar `tokens.json`, regenerar y verificar los archivos antes de hacer
commit. El libro utiliza `design/tokens.scss` y `oncodata-editorial.scss` en su
configuración global. El JavaScript de diagramas se limita a su geometría, sin duplicar la navegación nativa de Quarto.

## Componentes para capítulos nuevos

Quarto aplica el estilo a cualquier tabla, figura, encabezado, bloque de código
o callout sin marcado adicional. Los encabezados y subsecciones alternan los
acentos definidos en los tokens. Para controlar explícitamente un componente
pueden utilizarse las clases `acc-cyan`, `acc-purple`, `acc-green`,
`acc-orange`, `acc-pink` o las clases semánticas:

| Clase | Uso |
| --- | --- |
| `role-input` | Datos de origen |
| `role-integration` | Procesamiento, curación e integración |
| `role-storage` | Organización y persistencia |
| `role-service` | Servicios y acceso |
| `role-analysis` | Exploración y explotación científica |
| `role-neutral`, `role-compute` | Marco general e infraestructura |

Las tablas de dos columnas reservan más espacio a descripciones; las de cuatro
columnas usan un reparto de anchos definido para las comparativas tecnológicas.
Se pueden aplicar `table-key-value`, `table-technology` y `functional-matrix`.
Las celdas crecen en altura, no se oculta texto y las tablas anchas tienen
desplazamiento horizontal local en pantallas estrechas. En impresión A4 se
reajustan al ancho de página, con cabeceras repetidas y filas no partidas
cuando caben. `matrix-p`, `matrix-s`, `matrix-e` y `matrix-nd` representan
las insignias existentes; `od-highlight` es un marco para pasajes destacados.
Las asignaciones de acento por ID de figuras y tablas del capítulo original
son un mapa de compatibilidad en los tokens, no estilos independientes.

## Añadir un diagrama de arquitectura

Crear `diagrams/architecture-example.json` (nombre único):

```json
{
  "type": "flow",
  "title": "Ejemplo de flujo",
  "description": "Ingestión y persistencia de datos",
  "nodes": {
    "input": {"role": "input", "title": "Datos", "body": "Fuentes y metadatos"},
    "store": {"role": "storage", "title": "Persistencia", "body": "Modelo relacional"}
  },
  "rows": [["input"], ["store"]],
  "edges": [["input", "store"]]
}
```

Las tarjetas se dimensionan por contenido, con ajuste de líneas y altura de fila
uniforme. Las relaciones entre filas contiguas se enrutan automáticamente.
El tipo `scene` permite composiciones no lineales con primitivas vectoriales y
el componente `frame`; su geometría se especifica deliberadamente. Los roles,
paleta, marco, sombra, tipografía y tamaños se comparten entre ambos tipos.
Tras regenerar, insertar `figures/architecture-example.svg` como figura normal
de Quarto. La prueba `test_design.py` detecta fuentes/artefactos incompletos,
referencias SVG inválidas, desincronización y errores de disposición básicos.
La comprobación visual en navegador y la vista de impresión son parte de la
revisión de cambios de diseño.

## Tipografía de términos técnicos

JetBrains Mono distingue nombres de plataformas, lenguajes, herramientas,
protocolos, formatos e identificadores; Inter se mantiene para la exposición
científica y las descripciones. La escala `technical-font-scale` se define en
los tokens y se aplica sin fondos ni insignias adicionales.

`technical-terms.json` contiene el vocabulario revisado y sensible a mayúsculas.
Los renderizadores de diagramas y el filtro de tablas de Quarto lo comparten.
Para ampliar la cobertura de un término nuevo, añadirlo al vocabulario y
regenerar los artefactos. No se convierte indiscriminadamente cualquier sigla
o palabra en una etiqueta técnica; por ejemplo, la letra R aislada puede
representar tanto el lenguaje como el indicador de evidencia del documento.
En un capítulo nuevo puede marcarse un caso explícito con
`[R]{.od-technical}`, sin confundirlo con una referencia o código ejecutable.

El filtro de tablas aplica únicamente los tramos de texto de las celdas y no
modifica las citas, enlaces ni leyendas. Las etiquetas de los diagramas HTML
siguen siendo texto en el DOM, disponible para la traducción del navegador;
los SVG autónomos conservan los mismos términos como texto vectorial.

## Alcance

Sistema de presentación de la **documentación científica y técnica**. No
condiciona el stack del producto OncoData ni presupone que su futura interfaz
de aplicación sea una página de Quarto.

## Diagramas legibles y traducibles en HTML

El mismo JSON de cada diagrama produce dos representaciones. La primera es el
SVG autónomo, adecuado como recurso vectorial y salida no HTML. La segunda es
`diagram-fragments.json`, generado por `html_diagrams.py` y consumido por el
filtro Lua `diagrams.lua` después del procesamiento de referencias de Quarto.
Esto conserva las mismas rutas de figuras, las leyendas, los identificadores
y el texto de los QMD.

La salida HTML contiene todo el texto de los diagramas en el DOM de la página,
no en los SVG. Los rótulos son seleccionables y están disponibles para la
traducción del navegador. La traducción concreta depende del proveedor del
navegador; no se incluye un servicio de traducción ni un diccionario separado.

Los diagramas de flujo utilizan tarjetas HTML cuyo alto crece con el contenido.
`diagrams.js` dibuja únicamente las conexiones vectoriales y vuelve a
calcularlas si cambia el tamaño de las tarjetas. Los mapas de relaciones y el
Venn conservan su composición: el SVG decorativo no contiene texto y los
rótulos HTML se ubican en cajas declaradas en `htmlLayout`. Si al traducir se
alarga un rótulo, puede crecer la composición y desplazarse horizontalmente
dentro del propio marco, sin reducir el tamaño de letra.

Los tamaños de los rótulos HTML se controlan en los tokens `diagram-*-font`:
no dependen de la escala de la imagen. Para las escenas futuras, declarar
`htmlLayout.mode` como `flow` (filas y relaciones entre marcos) o `map`
(cajas de rótulos externos y composición específica). El filtro gestiona la
dependencia JavaScript a través de Quarto y solo la carga cuando hay diagramas.

## Tarjetas de navegación

El componente `.od-nav-card` es un enlace Markdown que Quarto resuelve a su
destino HTML. Se agrupa dentro de `.od-nav-grid`, una cuadrícula adaptable
que aprovecha los tokens de color, tipografía, radio y sombra del tema.
Las clases `.acc-purple`, `.acc-cyan`, `.acc-green` y los demás acentos
existentes controlan el color sin duplicar reglas. El título y la descripción
son texto HTML traducible, y toda la tarjeta es un enlace accesible por teclado.
Los iconos proceden de Bootstrap Icons, disponibles en la salida de Quarto.

Ejemplo de uso en un QMD (el destino debe corresponder a un documento existente):

```markdown
::: {.od-nav-grid}
[[<i class="bi bi-folder2-open" aria-hidden="true"></i>]{.od-nav-meta} [Título del proyecto]{.od-nav-title} [Descripción del proyecto.]{.od-nav-description} <i class="bi bi-arrow-right od-nav-arrow" aria-hidden="true"></i>](projects.qmd){.od-nav-card .acc-green}
:::
```

La numeración es opcional; en la portada identifica los capítulos del libro.
Las tarjetas admiten contenido de distinta longitud, se ajustan al ancho
disponible y mantienen una distribución de tres columnas en la impresión.

Para un catálogo de proyectos, combinar las tarjetas de navegación con la variante
`.od-project-grid` (dos columnas, una en pantallas estrechas). Cada tarjeta apunta
a un identificador de sección del libro. Los encabezados de ficha emplean
`.od-project-profile` y una clase de acento compartida; `.od-project-domain`
presenta el ámbito funcional y `.od-project-development` el enlace al repositorio
del desarrollo. Las matrices usan `.od-technology-matrix` y las figuras el
generador habitual de diagramas. No se asignan colores literales por proyecto.
