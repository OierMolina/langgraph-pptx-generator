# Agente LangGraph PPTX (DEV-113)

Este proyecto implementa un agente con LangGraph capaz de generar presentaciones de Microsoft PowerPoint (`.pptx`) a partir de instrucciones en lenguaje natural. La solución de esta rama corresponde a `Solución/paso1`, donde el agente crea presentaciones simples sin imágenes, con contenido textual estructurado y dos estilos visuales básicos.

## Objetivo

El objetivo del agente es transformar un prompt de usuario en una presentación PowerPoint lista para usar mediante un flujo sencillo:

1. El agente interpreta la petición del usuario y estructura las diapositivas.
2. La herramienta `generar_presentacion` crea el archivo `.pptx`.

En este paso, la responsabilidad del sistema es generar una portada, varias diapositivas de contenido con viñetas y aplicar un estilo visual básico (`profesional` o `creativo`) al resultado final.

## Arquitectura

La solución está organizada en dos piezas principales:

- `agent.py`: punto de entrada del asistente conversacional.
- `pptx_generator.py`: herramienta encargada de construir el archivo `.pptx`.

### `agent.py`

Este archivo carga las variables de entorno, inicializa `ChatGroq` con el modelo `llama-3.3-70b-versatile` y crea un agente con `create_react_agent`.

El agente:

- mantiene historial de conversación en memoria
- pide estilo si el usuario no lo indica
- genera una estructura de diapositivas con `titulo` y `puntos`
- llama una sola vez a la herramienta `generar_presentacion`

Además incluye un bucle interactivo por consola para poder usar el sistema como chat local.

### `generar_presentacion` en `pptx_generator.py`

Esta es la herramienta principal del agente. Recibe:

- `tema`: título global de la presentación
- `diapositivas`: lista de diccionarios con el contenido de cada slide
- `estilo`: `profesional` o `creativo`

Su responsabilidad es:

- crear la portada de la presentación
- generar diapositivas de contenido con título y viñetas
- aplicar un estilo visual básico según la opción elegida
- guardar el resultado como archivo `.pptx`

La herramienta genera una presentación simple, sin imágenes ni iconos, que es precisamente el alcance definido para `paso1`.

## Flujo General

El flujo real del proyecto en esta rama es:

`Usuario -> agente -> generar_presentacion -> archivo .pptx`

Es decir, el usuario conversa con el agente, el agente estructura la presentación y la herramienta renderiza el PowerPoint final.

## Código Principal

```python
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from pptx_generator import generar_presentacion


load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")

system_prompt = (
    "Eres un asistente experto en crear presentaciones PowerPoint simples, sin imagenes. "
    "Tu trabajo en este paso es generar contenido textual y crear el archivo usando obligatoriamente la herramienta "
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
Hazme una presentación de 4 diapositivas sobre la inteligencia artificial en medicina con estilo profesional.
```

Si la clave es válida y las dependencias están instaladas, el flujo generará un archivo `.pptx` en la raíz del proyecto.

## Estilos Disponibles

Actualmente el agente soporta dos estilos:

- `profesional`
- `creativo`

La diferencia entre ambos afecta principalmente a:

- paleta de color
- tono visual general
- portada y bloques de contenido

En `paso1` esta variación es intencionadamente simple, ya que el objetivo es contar con presentaciones funcionales basadas en texto.

## Dependencias Principales

El proyecto se apoya en estas librerías:

- `langgraph`
- `langchain-groq`
- `python-pptx`
- `python-dotenv`

## Limitaciones Actuales

Esta rama corresponde a la primera fase del ticket, por lo que tiene algunas limitaciones intencionadas:

- no inserta imágenes ni iconos
- no usa búsqueda visual ni recursos externos
- el diseño es simple y orientado a cumplir el flujo básico

Estas limitaciones encajan con el alcance de `Solución/paso1`, cuyo objetivo es disponer de un agente funcional capaz de generar PowerPoints simples con estilos básicos.
