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
configuración global. No necesita JavaScript adicional.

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

## Alcance

Sistema de presentación de la **documentación científica y técnica**. No
condiciona el stack del producto OncoData ni presupone que su futura interfaz
de aplicación sea una página de Quarto.
