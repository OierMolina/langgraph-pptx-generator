# DEV-113 - Agente generador de PowerPoints

## Enunciado del reto

El objetivo de este ticket es construir un agente basado en LangGraph capaz de recibir un tema y generar un archivo `.pptx`.

La solución deberá desarrollarse en la rama `solucion`.

## Objetivo

Crear un agente que:

- Reciba un tema como entrada.
- Genere la estructura de una presentación.
- Exporte el resultado a un archivo PowerPoint (`.pptx`).

## Alcance del reto

### Paso 1

Crear un agente que:

- Genere la estructura de diapositivas a partir de un tema.
- Defina para cada diapositiva un título y una lista de viñetas.
- Guarde el resultado en un PowerPoint simple.
- Permita elegir entre al menos un par de estilos de diseño, por ejemplo:
  - `profesional`
  - `creativo`

### Paso 2

Ampliar el agente para que:

- Incorpore una herramienta de generación de imágenes o iconos.
- Inserte esos recursos visuales dentro de las diapositivas generadas.

## Entregable esperado

Una implementación funcional del agente en la rama `solucion`, junto con las instrucciones necesarias para ejecutar la generación de presentaciones en local.
