# Agente LangGraph PPTX (DEV-113)

Este proyecto implementa un agente con LangGraph capaz de generar presentaciones de Microsoft PowerPoint (`.pptx`) a partir de instrucciones en lenguaje natural. La solución combina generación de contenido, selección de estilo visual y búsqueda de apoyo gráfico en internet para producir una presentación lista para revisar.

## Objetivo

El objetivo del agente es transformar un prompt de usuario en una presentación PowerPoint con texto e imágenes mediante un flujo sencillo:

1. El agente interpreta la petición del usuario y estructura las diapositivas.
2. La herramienta `generar_presentacion` crea el archivo `.pptx`.
3. Si las diapositivas no incluyen imágenes locales, el sistema busca recursos visuales en internet y los inserta automáticamente.

Este enfoque permite separar la conversación con el usuario de la lógica de generación del PowerPoint, manteniendo el proyecto fácil de extender.

## Arquitectura

La solución está organizada en tres piezas principales:

- `agent.py`: punto de entrada del asistente conversacional.
- `pptx_generator.py`: herramienta principal que construye el archivo `.pptx`.
- `visual_generator.py`: módulo auxiliar que busca y descarga imágenes desde internet para enriquecer las diapositivas.

### `agent.py`

Este archivo carga las variables de entorno, inicializa `ChatGroq` con el modelo `llama-3.3-70b-versatile` y crea un agente con `create_react_agent`.

El agente:

- mantiene historial de conversación en memoria
- pide estilo si el usuario no lo indica
- genera una estructura de diapositivas con `titulo`, `puntos` e `imagen_query`
- llama una sola vez a la herramienta `generar_presentacion`

Además incluye un bucle interactivo por consola para poder usar el sistema como chat local.

### `generar_presentacion` en `pptx_generator.py`

Esta es la herramienta principal del agente. Recibe:

- `tema`: título global de la presentación
- `diapositivas`: lista de diccionarios con el contenido de cada slide
- `estilo`: `profesional` o `creativo`

Su responsabilidad es:

- generar la portada
- crear las diapositivas de contenido
- aplicar una plantilla visual simple según el estilo
- insertar una imagen por diapositiva si existe `imagen_path`
- guardar el resultado como archivo `.pptx`

Si las diapositivas no incluyen imagen local, la propia herramienta invoca internamente la generación de recursos visuales antes de construir el PowerPoint.

### `generar_recursos_visuales` en `visual_generator.py`

Este módulo busca imágenes en internet usando Wikimedia Commons y descarga una por diapositiva.

El proceso sigue esta idea:

- usa el campo `imagen_query` para buscar una imagen relevante
- filtra resultados poco útiles como escaneos, posters, logos o documentos
- prioriza imágenes horizontales y con mejor encaje visual
- descarga el archivo a `generated_assets/`
- normaliza la imagen para que encaje mejor en el layout del PowerPoint

Si no encuentra una imagen válida, genera un recurso visual de fallback para no romper la generación del `.pptx`.

## Flujo General

El flujo real del proyecto es:

`Usuario -> agente -> generar_presentacion -> generar_recursos_visuales (si hace falta) -> archivo .pptx`

Es decir, el usuario habla con el agente, el agente estructura la presentación y la herramienta principal se encarga del render final, incluyendo el apoyo visual.

## Código Principal

```python
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from pptx_generator import generar_presentacion


load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")

system_prompt = (
    "Eres un asistente experto en crear presentaciones PowerPoint con apoyo visual. "
    "Tu trabajo es estructurar el contenido textual y crear el archivo final usando obligatoriamente la herramienta "
    "generar_presentacion."
)

agent = create_react_agent(
    llm,
    tools=[generar_presentacion],
    prompt=system_prompt,
)


def main() -> None:
    messages = []

    try:
        while True:
            user_input = input("Tu mensaje: ")
            if not user_input.strip():
                print("Asistente: Escribe una petición para generar la presentación o pulsa Ctrl+C para salir.")
                continue

            messages.append(("user", user_input))
            response = agent.invoke({"messages": messages})
            assistant_message = response["messages"][-1]
            messages = response["messages"]
            print(f"Asistente: {assistant_message.content}")
    except (EOFError, KeyboardInterrupt):
        print("\nSaliendo del asistente. Hasta luego.")


if __name__ == "__main__":
    main()
```

## Instrucciones de Uso

1. Instala las dependencias del proyecto:

```bash
pip install -r requirements.txt
```

2. Configura el archivo `.env` a partir de `.env.example` e incluye tu clave:

```env
GROQ_API_KEY=tu_clave_aqui
```

3. Ejecuta el agente:

```bash
python agent.py
```

4. Escribe una petición como esta:

```text
Hazme una presentación de 4 diapositivas sobre la evolución de los coches eléctricos con estilo creativo y añade apoyo visual.
```

Si la clave es válida y las dependencias están instaladas, el flujo generará:

- un archivo `.pptx` en la raíz del proyecto
- imágenes descargadas o generadas en `generated_assets/`

## Estilos Disponibles

Actualmente el agente soporta dos estilos:

- `profesional`
- `creativo`

La diferencia entre ambos afecta principalmente a:

- paleta de color
- tono visual general
- portada y bloques de contenido

## Dependencias Principales

El proyecto se apoya en estas librerías:

- `langgraph`
- `langchain-groq`
- `python-pptx`
- `python-dotenv`
- `Pillow`

## Limitaciones Actuales

Aunque el sistema ya genera presentaciones utilizables, hay algunas limitaciones conocidas:

- la calidad de las imágenes depende de los resultados disponibles en internet
- el contenido depende de la consistencia del modelo al estructurar las diapositivas
- el diseño es intencionadamente simple y todavía puede refinarse

Estas limitaciones encajan con el alcance del ticket `DEV-113`, cuyo objetivo es disponer de un agente funcional capaz de generar presentaciones con apoyo visual.
