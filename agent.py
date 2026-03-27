from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

from pptx_generator import generar_presentacion


load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile")

system_prompt = (
    "Eres un asistente experto en crear presentaciones PowerPoint simples, sin imagenes. "
    "Tu trabajo en este paso es generar contenido textual y crear el archivo usando obligatoriamente la herramienta "
    "generar_presentacion. "
    "Si el usuario no indica un estilo, debes preguntar antes de continuar. Los estilos validos son solo "
    "'profesional' y 'creativo'. "
    "REGLA CRITICA: cuando ya tengas claro el contenido, llama a generar_presentacion UNA SOLA VEZ y despues "
    "detente. No repitas la llamada. "
    "El argumento 'diapositivas' debe ser una lista de diccionarios con exactamente esta forma: "
    "[{'titulo': '...', 'puntos': ['...', '...']}]. "
    "No uses otros nombres de claves. No envies una lista de strings. "
    "Usa texto simple y claro en espanol, evitando caracteres raros o formatos especiales. "
    "Tras la herramienta, confirma brevemente que el PowerPoint se ha generado."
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
